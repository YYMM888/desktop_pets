"""Pet state service - CRUD operations and state decay."""

from datetime import datetime, timezone

from backend.core.constants import (
    PET_STATE_FILE,
    STAT_MAX,
    STAT_MIN,
)
from backend.core.file_manager import FileManager
from backend.core.logger import get_logger
from backend.models.pet_state import PetState, PetStatePatch
from backend.services.cache_service import CacheService

logger = get_logger("pet_state_service")

CACHE_KEY = "pet_state"


class PetStateService:
    """Business logic for pet state management."""

    def __init__(self, file_manager: FileManager, cache: CacheService) -> None:
        self._fm = file_manager
        self._cache = cache

    def get_state(self) -> PetState:
        cached = self._cache.get(CACHE_KEY)
        if cached is not None:
            return cached

        data = self._fm.read_json(PET_STATE_FILE)
        if data is None:
            data = self._fm.ensure_defaults(PET_STATE_FILE)

        state = PetState.model_validate(data)
        self._cache.set(CACHE_KEY, state)
        return state

    def update_state(self, patch: PetStatePatch) -> PetState:
        state = self.get_state()

        if patch.name is not None:
            state.pet.name = patch.name
        if patch.stats is not None:
            state.stats = patch.stats
        if patch.behavior_state is not None:
            state.behavior.previous_state = state.behavior.current_state
            state.behavior.current_state = patch.behavior_state
            state.behavior.state_entered_at = datetime.now(timezone.utc)

        state.last_updated = datetime.now(timezone.utc)
        self._persist(state)
        return state

    def replace_state(self, new_state: PetState) -> PetState:
        new_state.last_updated = datetime.now(timezone.utc)
        self._persist(new_state)
        return new_state

    def reset_state(self) -> PetState:
        self._fm.delete_file(PET_STATE_FILE)
        data = self._fm.ensure_defaults(PET_STATE_FILE)
        state = PetState.model_validate(data)
        self._cache.set(CACHE_KEY, state)
        return state

    def apply_decay(self, hunger_rate: float, energy_rate: float, happiness_rate: float) -> PetState:
        state = self.get_state()

        state.stats.hunger = self._clamp(state.stats.hunger + hunger_rate)
        state.stats.energy = self._clamp(state.stats.energy + energy_rate)
        state.stats.happiness = self._clamp(state.stats.happiness + happiness_rate)
        state.last_updated = datetime.now(timezone.utc)

        self._persist(state)
        return state

    def apply_action_effects(
        self, hunger: float = 0, energy: float = 0, happiness: float = 0, health: float = 0
    ) -> PetState:
        state = self.get_state()

        state.stats.hunger = self._clamp(state.stats.hunger + hunger)
        state.stats.energy = self._clamp(state.stats.energy + energy)
        state.stats.happiness = self._clamp(state.stats.happiness + happiness)
        state.stats.health = self._clamp(state.stats.health + health)
        state.last_updated = datetime.now(timezone.utc)

        self._persist(state)
        return state

    def increment_interaction_count(self, action_id: str | None = None) -> None:
        state = self.get_state()
        state.meta.total_interactions += 1
        if action_id == "feed":
            state.meta.times_fed += 1
        elif action_id == "play":
            state.meta.times_played += 1
        self._persist(state)

    def _persist(self, state: PetState) -> None:
        self._fm.write_json(PET_STATE_FILE, state.model_dump(mode="json"))
        self._cache.set(CACHE_KEY, state)

    @staticmethod
    def _clamp(value: float) -> float:
        return max(STAT_MIN, min(STAT_MAX, value))
