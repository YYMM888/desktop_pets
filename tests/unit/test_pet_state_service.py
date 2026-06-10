"""Unit tests for PetStateService."""

import pytest

from backend.models.pet_state import PetStatePatch
from backend.services.pet_state_service import PetStateService


class TestGetState:
    def test_get_state_returns_defaults_on_first_call(self, pet_state_service: PetStateService):
        state = pet_state_service.get_state()
        assert state.pet.name == "Pixel"
        assert state.stats.hunger == 20.0
        assert state.stats.energy == 80.0

    def test_get_state_uses_cache(self, pet_state_service: PetStateService):
        state1 = pet_state_service.get_state()
        state2 = pet_state_service.get_state()
        assert state1.pet.id == state2.pet.id

    def test_get_state_version(self, pet_state_service: PetStateService):
        state = pet_state_service.get_state()
        assert state.version == 1


class TestUpdateState:
    def test_update_name(self, pet_state_service: PetStateService):
        patch = PetStatePatch(name="Whiskers")
        state = pet_state_service.update_state(patch)
        assert state.pet.name == "Whiskers"

    def test_update_stats(self, pet_state_service: PetStateService):
        from backend.models.pet_state import PetStats
        new_stats = PetStats(hunger=50.0, energy=50.0, happiness=50.0, health=90.0)
        patch = PetStatePatch(stats=new_stats)
        state = pet_state_service.update_state(patch)
        assert state.stats.hunger == 50.0
        assert state.stats.energy == 50.0

    def test_update_behavior_state(self, pet_state_service: PetStateService):
        patch = PetStatePatch(behavior_state="happy")
        state = pet_state_service.update_state(patch)
        assert state.behavior.current_state == "happy"
        assert state.behavior.previous_state == "idle"

    def test_update_persists(self, pet_state_service: PetStateService):
        patch = PetStatePatch(name="Persistent")
        pet_state_service.update_state(patch)

        pet_state_service._cache.clear()
        state = pet_state_service.get_state()
        assert state.pet.name == "Persistent"


class TestDecay:
    def test_apply_decay_increases_hunger(self, pet_state_service: PetStateService):
        state_before = pet_state_service.get_state()
        hunger_before = state_before.stats.hunger

        state_after = pet_state_service.apply_decay(0.5, -0.3, -0.2)
        assert state_after.stats.hunger == hunger_before + 0.5

    def test_apply_decay_decreases_energy(self, pet_state_service: PetStateService):
        state_before = pet_state_service.get_state()
        energy_before = state_before.stats.energy

        state_after = pet_state_service.apply_decay(0.5, -0.3, -0.2)
        assert state_after.stats.energy == energy_before - 0.3

    def test_decay_clamps_at_zero(self, pet_state_service: PetStateService):
        from backend.models.pet_state import PetStats, PetStatePatch
        pet_state_service.update_state(
            PetStatePatch(stats=PetStats(hunger=0, energy=2, happiness=1, health=100))
        )

        state = pet_state_service.apply_decay(-5.0, -5.0, -5.0)
        assert state.stats.hunger == 0.0
        assert state.stats.energy == 0.0
        assert state.stats.happiness == 0.0

    def test_decay_clamps_at_max(self, pet_state_service: PetStateService):
        from backend.models.pet_state import PetStats, PetStatePatch
        pet_state_service.update_state(
            PetStatePatch(stats=PetStats(hunger=99, energy=80, happiness=70, health=100))
        )

        state = pet_state_service.apply_decay(5.0, 0, 0)
        assert state.stats.hunger == 100.0


class TestActionEffects:
    def test_apply_action_effects(self, pet_state_service: PetStateService):
        state_before = pet_state_service.get_state()
        h_before = state_before.stats.happiness

        state = pet_state_service.apply_action_effects(happiness=10.0)
        assert state.stats.happiness == h_before + 10.0

    def test_apply_negative_effects(self, pet_state_service: PetStateService):
        state = pet_state_service.apply_action_effects(hunger=-25.0)
        assert state.stats.hunger == 0.0  # 20 - 25 clamped to 0


class TestReset:
    def test_reset_state(self, pet_state_service: PetStateService):
        pet_state_service.update_state(PetStatePatch(name="Changed"))
        state = pet_state_service.reset_state()
        assert state.pet.name == "Pixel"


class TestIncrementInteraction:
    def test_increment_total(self, pet_state_service: PetStateService):
        pet_state_service.increment_interaction_count()
        state = pet_state_service.get_state()
        assert state.meta.total_interactions == 1

    def test_increment_feed(self, pet_state_service: PetStateService):
        pet_state_service.increment_interaction_count("feed")
        state = pet_state_service.get_state()
        assert state.meta.times_fed == 1
        assert state.meta.total_interactions == 1

    def test_increment_play(self, pet_state_service: PetStateService):
        pet_state_service.increment_interaction_count("play")
        state = pet_state_service.get_state()
        assert state.meta.times_played == 1
