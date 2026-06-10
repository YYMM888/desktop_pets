"""Unit tests for BehaviorService."""

import time

import pytest

from backend.core.exceptions import CooldownActiveError
from backend.models.behavior import BehaviorState, BehaviorTrigger
from backend.models.pet_state import PetStatePatch, PetStats
from backend.services.behavior_service import BehaviorService


class TestGetCurrentBehavior:
    def test_idle_state_on_normal_stats(self, behavior_service: BehaviorService):
        info = behavior_service.get_current_behavior()
        assert info.current_state == BehaviorState.IDLE

    def test_hungry_state_when_hunger_high(
        self, behavior_service: BehaviorService, pet_state_service
    ):
        pet_state_service.update_state(
            PetStatePatch(stats=PetStats(hunger=75, energy=80, happiness=70, health=100))
        )
        info = behavior_service.get_current_behavior()
        assert info.current_state == BehaviorState.HUNGRY

    def test_sleepy_state_when_energy_low(
        self, behavior_service: BehaviorService, pet_state_service
    ):
        pet_state_service.update_state(
            PetStatePatch(stats=PetStats(hunger=20, energy=15, happiness=70, health=100))
        )
        info = behavior_service.get_current_behavior()
        assert info.current_state == BehaviorState.SLEEPY

    def test_sad_state_when_happiness_low(
        self, behavior_service: BehaviorService, pet_state_service
    ):
        pet_state_service.update_state(
            PetStatePatch(stats=PetStats(hunger=20, energy=80, happiness=20, health=100))
        )
        info = behavior_service.get_current_behavior()
        assert info.current_state == BehaviorState.SAD

    def test_hunger_priority_over_sleepy(
        self, behavior_service: BehaviorService, pet_state_service
    ):
        pet_state_service.update_state(
            PetStatePatch(stats=PetStats(hunger=80, energy=15, happiness=70, health=100))
        )
        info = behavior_service.get_current_behavior()
        assert info.current_state == BehaviorState.HUNGRY

    def test_available_actions_returned(self, behavior_service: BehaviorService):
        info = behavior_service.get_current_behavior()
        assert len(info.available_actions) > 0


class TestTriggerAction:
    def test_feed_action(self, behavior_service: BehaviorService, pet_state_service):
        trigger = BehaviorTrigger(action_id="feed")
        transition = behavior_service.trigger_action(trigger)
        assert transition.to_state == BehaviorState.EATING
        assert transition.triggered_by == "feed"

        state = pet_state_service.get_state()
        assert state.stats.hunger < 20.0  # decreased by 25, clamped to 0

    def test_play_action(self, behavior_service: BehaviorService, pet_state_service):
        trigger = BehaviorTrigger(action_id="play")
        transition = behavior_service.trigger_action(trigger)
        assert transition.to_state == BehaviorState.PLAYING

    def test_cooldown_enforcement(self, behavior_service: BehaviorService):
        trigger = BehaviorTrigger(action_id="feed")
        behavior_service.trigger_action(trigger)

        with pytest.raises(CooldownActiveError):
            behavior_service.trigger_action(trigger)

    def test_invalid_action_raises(self, behavior_service: BehaviorService):
        from backend.core.exceptions import InvalidStateTransitionError
        trigger = BehaviorTrigger(action_id="nonexistent")
        with pytest.raises(InvalidStateTransitionError):
            behavior_service.trigger_action(trigger)

    def test_pet_action_no_cooldown(self, behavior_service: BehaviorService):
        trigger = BehaviorTrigger(action_id="pet")
        behavior_service.trigger_action(trigger)
        # Should not raise since cooldown is 0
        behavior_service.trigger_action(trigger)

    def test_action_increments_interaction_count(
        self, behavior_service: BehaviorService, pet_state_service
    ):
        trigger = BehaviorTrigger(action_id="feed")
        behavior_service.trigger_action(trigger)

        state = pet_state_service.get_state()
        assert state.meta.times_fed == 1
        assert state.meta.total_interactions == 1


class TestGetActions:
    def test_returns_all_actions(self, behavior_service: BehaviorService):
        actions = behavior_service.get_actions()
        assert len(actions) == 3
        ids = [a.id for a in actions]
        assert "feed" in ids
        assert "play" in ids
        assert "pet" in ids
