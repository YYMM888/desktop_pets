"""Integration tests for pet state API."""

import json
from pathlib import Path
from unittest.mock import patch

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
def app_client(tmp_path: Path):
    """Create a test client with fully isolated services."""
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


class TestPetStateAPI:
    def test_get_state_returns_defaults(self, app_client):
        response = app_client.get("/api/pet/state")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["data"]["pet"]["name"] == "Pixel"

    def test_patch_state(self, app_client):
        response = app_client.patch(
            "/api/pet/state",
            json={"name": "Fluffy"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["data"]["pet"]["name"] == "Fluffy"

    def test_patch_persists(self, app_client):
        app_client.patch("/api/pet/state", json={"name": "Persistent"})
        response = app_client.get("/api/pet/state")
        assert response.json()["data"]["pet"]["name"] == "Persistent"

    def test_put_state(self, app_client):
        state = app_client.get("/api/pet/state").json()["data"]
        state["pet"]["name"] = "Replaced"
        response = app_client.put("/api/pet/state", json=state)
        assert response.status_code == 200
        assert response.json()["data"]["pet"]["name"] == "Replaced"

    def test_reset_state(self, app_client):
        app_client.patch("/api/pet/state", json={"name": "Changed"})
        response = app_client.post("/api/pet/reset")
        assert response.status_code == 200
        assert response.json()["data"]["pet"]["name"] == "Pixel"


class TestBehaviorAPI:
    def test_get_behavior(self, app_client):
        response = app_client.get("/api/pet/behavior")
        assert response.status_code == 200
        data = response.json()["data"]
        assert "current_state" in data

    def test_trigger_action(self, app_client):
        response = app_client.post(
            "/api/pet/behavior/trigger",
            json={"action_id": "feed"},
        )
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["to_state"] == "eating"

    def test_trigger_cooldown(self, app_client):
        app_client.post("/api/pet/behavior/trigger", json={"action_id": "feed"})
        response = app_client.post(
            "/api/pet/behavior/trigger", json={"action_id": "feed"}
        )
        assert response.status_code == 429

    def test_get_actions(self, app_client):
        response = app_client.get("/api/pet/actions")
        assert response.status_code == 200
        actions = response.json()["data"]
        assert len(actions) >= 3


class TestInteractionsAPI:
    def test_post_interaction(self, app_client):
        response = app_client.post(
            "/api/interactions",
            json={"event_type": "click", "event_subtype": "pet"},
        )
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["id"] >= 1
        assert data["event_type"] == "click"

    def test_get_interactions(self, app_client):
        app_client.post("/api/interactions", json={"event_type": "click"})
        response = app_client.get("/api/interactions")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["total"] >= 1

    def test_get_interactions_filter_by_type(self, app_client):
        app_client.post("/api/interactions", json={"event_type": "click"})
        import time; time.sleep(0.25)
        app_client.post("/api/interactions", json={"event_type": "drag"})

        response = app_client.get("/api/interactions?event_type=click")
        data = response.json()["data"]
        assert all(r["event_type"] == "click" for r in data["items"])

    def test_get_stats(self, app_client):
        app_client.post("/api/interactions", json={"event_type": "click"})
        response = app_client.get("/api/interactions/stats")
        assert response.status_code == 200
        stats = response.json()["data"]
        assert stats["total_count"] >= 1


class TestConfigAPI:
    def test_get_config(self, app_client):
        response = app_client.get("/api/config")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["pet"]["name"] == "Pixel"

    def test_update_config(self, app_client):
        response = app_client.put(
            "/api/config",
            json={"pet": {"name": "Updated", "species": "dog"}},
        )
        assert response.status_code == 200
        assert response.json()["data"]["pet"]["name"] == "Updated"

    def test_reset_config(self, app_client):
        app_client.put("/api/config", json={"pet": {"name": "X", "species": "cat"}})
        response = app_client.post("/api/config/reset")
        assert response.status_code == 200
        assert response.json()["data"]["pet"]["name"] == "Pixel"


class TestSystemAPI:
    def test_health_check(self, app_client):
        response = app_client.get("/api/health")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["status"] == "healthy"
        assert "uptime_seconds" in data

    def test_window_state(self, app_client):
        response = app_client.get("/api/window/state")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["visibility"] == "visible"

    def test_window_toggle(self, app_client):
        response = app_client.post(
            "/api/window/toggle",
            json={"visible": False},
        )
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["visibility"] == "hidden"
