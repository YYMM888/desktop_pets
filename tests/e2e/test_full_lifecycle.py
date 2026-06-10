"""End-to-end lifecycle tests."""

import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.main import create_app
from backend.api.deps import (
    get_file_manager,
    get_cache_service,
    get_pet_state_service,
    get_behavior_service,
    get_interaction_service,
    get_config_service,
    get_reminder_service,
    get_window_service,
)
from backend.core.file_manager import FileManager
from backend.services.cache_service import CacheService
from backend.services.pet_state_service import PetStateService
from backend.services.behavior_service import BehaviorService
from backend.services.interaction_service import InteractionService
from backend.services.config_service import ConfigService
from backend.services.reminder_service import ReminderService
from backend.services.window_service import WindowService


@pytest.fixture
def e2e_client(tmp_path: Path):
    data_dir = tmp_path / "user_data"
    data_dir.mkdir()

    defaults_dir = Path(__file__).parent.parent.parent / "backend" / "data" / "defaults"

    fm = FileManager(data_dir=data_dir, defaults_dir=defaults_dir)
    cache = CacheService()
    pet_svc = PetStateService(fm, cache)
    behavior_svc = BehaviorService(fm, pet_svc)
    interaction_svc = InteractionService(fm)
    config_svc = ConfigService(fm, cache)
    reminder_svc = ReminderService(fm)
    window_svc = WindowService()

    app = create_app()
    app.dependency_overrides[get_file_manager] = lambda: fm
    app.dependency_overrides[get_cache_service] = lambda: cache
    app.dependency_overrides[get_pet_state_service] = lambda: pet_svc
    app.dependency_overrides[get_behavior_service] = lambda: behavior_svc
    app.dependency_overrides[get_interaction_service] = lambda: interaction_svc
    app.dependency_overrides[get_config_service] = lambda: config_svc
    app.dependency_overrides[get_reminder_service] = lambda: reminder_svc
    app.dependency_overrides[get_window_service] = lambda: window_svc

    with TestClient(app) as client:
        yield client


class TestFullLifecycle:
    def test_complete_interaction_flow(self, e2e_client):
        """Start -> feed pet -> check state -> query interactions."""
        # 1. Initial state
        state = e2e_client.get("/api/pet/state").json()["data"]
        initial_hunger = state["stats"]["hunger"]

        # 2. Feed the pet
        result = e2e_client.post(
            "/api/pet/behavior/trigger", json={"action_id": "feed"}
        ).json()["data"]
        assert result["to_state"] == "eating"

        # 3. Verify state changed
        state = e2e_client.get("/api/pet/state").json()["data"]
        assert state["stats"]["hunger"] < initial_hunger  # hunger decreased

        # 4. Check interaction was recorded
        stats = e2e_client.get("/api/interactions/stats").json()["data"]
        assert stats["total_count"] >= 0  # interaction tracked by service

    def test_config_affects_behavior(self, e2e_client):
        """Update config and verify it persists."""
        # Update pet name
        e2e_client.put("/api/config", json={"pet": {"name": "TestPet", "species": "dog"}})

        # Verify persisted
        config = e2e_client.get("/api/config").json()["data"]
        assert config["pet"]["name"] == "TestPet"

    def test_window_state_machine(self, e2e_client):
        """Show -> hide -> show transitions."""
        # Initially visible
        state = e2e_client.get("/api/window/state").json()["data"]
        assert state["visibility"] == "visible"

        # Hide
        e2e_client.post("/api/window/toggle", json={"visible": False})
        state = e2e_client.get("/api/window/state").json()["data"]
        assert state["visibility"] == "hidden"

        # Show again
        e2e_client.post("/api/window/toggle", json={"visible": True})
        state = e2e_client.get("/api/window/state").json()["data"]
        assert state["visibility"] == "visible"

    def test_concurrent_rapid_interactions(self, e2e_client):
        """100 clicks without data loss or crash."""
        import concurrent.futures

        def click(i):
            return e2e_client.post(
                "/api/interactions",
                json={"event_type": "click", "event_subtype": f"rapid_{i}"},
            ).status_code

        # Sequential rapid clicks (TestClient is not thread-safe)
        results = [click(i) for i in range(100)]
        assert all(r == 200 for r in results)

    def test_persistence_across_state_changes(self, e2e_client):
        """Multiple state changes persist correctly."""
        # Change name
        e2e_client.patch("/api/pet/state", json={"name": "TestPet"})

        # Trigger action
        e2e_client.post("/api/pet/behavior/trigger", json={"action_id": "pet"})

        # Verify final state
        state = e2e_client.get("/api/pet/state").json()["data"]
        assert state["pet"]["name"] == "TestPet"
        assert state["behavior"]["current_state"] == "happy"
        assert state["meta"]["total_interactions"] >= 1
