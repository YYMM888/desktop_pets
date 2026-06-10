"""Behavior state machine service."""

import time
from datetime import datetime, timezone

from backend.core.constants import (
    ACTIONS_FILE,
    ENERGY_THRESHOLD,
    HAPPINESS_THRESHOLD,
    HUNGER_THRESHOLD,
)
from backend.core.exceptions import CooldownActiveError, InvalidStateTransitionError
from backend.core.file_manager import FileManager
from backend.core.logger import get_logger
from backend.models.behavior import (
    Action,
    ActionEffect,
    BehaviorInfo,
    BehaviorState,
    BehaviorTransition,
    BehaviorTrigger,
)
from backend.models.pet_state import PetState
from backend.services.pet_state_service import PetStateService

logger = get_logger("behavior_service")


class BehaviorService:
    """Manages pet behavior state machine and action execution."""

    def __init__(self, file_manager: FileManager, pet_state_service: PetStateService) -> None:
        self._fm = file_manager
        self._pet_state_service = pet_state_service
        self._actions: list[Action] = []
        self._cooldowns: dict[str, float] = {}
        self._load_actions()

    def _load_actions(self) -> None:
        data = self._fm.read_json(ACTIONS_FILE)
        if data is None:
            data = self._fm.ensure_defaults(ACTIONS_FILE)
        actions_list = data.get("actions", []) if isinstance(data, dict) else []
        self._actions = [Action.model_validate(a) for a in actions_list]

    def get_current_behavior(self) -> BehaviorInfo:
        state = self._pet_state_service.get_state()
        evaluated_state = self._evaluate_state(state)

        if evaluated_state.value != state.behavior.current_state:
            self._pet_state_service.update_state(
                __import__("backend.models.pet_state", fromlist=["PetStatePatch"]).PetStatePatch(
                    behavior_state=evaluated_state.value
                )
            )

        available = self._get_available_actions()
        return BehaviorInfo(
            current_state=evaluated_state,
            available_actions=available,
            animation_variant=state.behavior.animation_variant,
        )

    def trigger_action(self, trigger: BehaviorTrigger) -> BehaviorTransition:
        action = self._find_action(trigger.action_id)
        if action is None:
            raise InvalidStateTransitionError("unknown", trigger.action_id)

        self._check_cooldown(action)

        state = self._pet_state_service.get_state()
        from_state = BehaviorState(state.behavior.current_state)

        self._pet_state_service.apply_action_effects(
            hunger=action.effects.hunger,
            energy=action.effects.energy,
            happiness=action.effects.happiness,
            health=action.effects.health,
        )

        from backend.models.pet_state import PetStatePatch
        self._pet_state_service.update_state(
            PetStatePatch(behavior_state=action.triggers_behavior.value)
        )

        self._cooldowns[action.id] = time.monotonic() + action.cooldown_seconds
        self._pet_state_service.increment_interaction_count(action.id)

        return BehaviorTransition(
            from_state=from_state,
            to_state=action.triggers_behavior,
            triggered_by=action.id,
            animation_duration_ms=action.animation_duration_ms,
        )

    def get_actions(self) -> list[Action]:
        return self._actions

    def _get_available_actions(self) -> list[Action]:
        now = time.monotonic()
        return [a for a in self._actions if self._cooldowns.get(a.id, 0) <= now]

    def _find_action(self, action_id: str) -> Action | None:
        for action in self._actions:
            if action.id == action_id:
                return action
        return None

    def _check_cooldown(self, action: Action) -> None:
        deadline = self._cooldowns.get(action.id, 0)
        remaining = deadline - time.monotonic()
        if remaining > 0:
            raise CooldownActiveError(action.id, remaining)

    def _evaluate_state(self, state: PetState) -> BehaviorState:
        if state.stats.hunger >= HUNGER_THRESHOLD:
            return BehaviorState.HUNGRY
        if state.stats.energy <= ENERGY_THRESHOLD:
            return BehaviorState.SLEEPY
        if state.stats.happiness <= HAPPINESS_THRESHOLD:
            return BehaviorState.SAD
        return BehaviorState(state.behavior.current_state)
