"""Shared test fixtures."""

import json
import shutil
from pathlib import Path

import pytest

from backend.core.file_manager import FileManager
from backend.services.cache_service import CacheService
from backend.services.pet_state_service import PetStateService
from backend.services.behavior_service import BehaviorService
from backend.services.interaction_service import InteractionService
from backend.services.config_service import ConfigService


@pytest.fixture
def tmp_data_dir(tmp_path: Path) -> Path:
    """Create a temporary data directory."""
    data_dir = tmp_path / "user_data"
    data_dir.mkdir()
    return data_dir


@pytest.fixture
def defaults_dir(tmp_path: Path) -> Path:
    """Create a temporary defaults directory with default files."""
    defaults = tmp_path / "defaults"
    defaults.mkdir()

    config = {
        "version": 1,
        "pet": {"name": "Pixel", "species": "cat"},
        "window": {
            "always_on_top": True,
            "start_minimized": False,
            "position_x": 100,
            "position_y": 100,
            "width": 200,
            "height": 200,
            "opacity": 1.0,
        },
        "behavior": {
            "decay_interval_seconds": 60,
            "hunger_rate": 0.5,
            "energy_rate": -0.3,
            "happiness_rate": -0.2,
        },
        "storage": {
            "data_dir": "./user_data",
            "max_interaction_records": 50000,
            "log_retention_days": 7,
            "backup_count": 10,
        },
        "server": {"host": "127.0.0.1", "port": 18721},
    }
    (defaults / "config.json").write_text(json.dumps(config), encoding="utf-8")

    pet_state = {
        "version": 1,
        "last_updated": None,
        "pet": {
            "id": "test-pet-id",
            "name": "Pixel",
            "species": "cat",
            "birth_date": None,
            "age_days": 0,
        },
        "stats": {"hunger": 20.0, "energy": 80.0, "happiness": 70.0, "health": 100.0},
        "behavior": {
            "current_state": "idle",
            "previous_state": "idle",
            "state_entered_at": None,
            "animation_variant": 0,
        },
        "meta": {
            "total_interactions": 0,
            "times_fed": 0,
            "times_played": 0,
            "longest_session_minutes": 0.0,
        },
    }
    (defaults / "pet_state.json").write_text(json.dumps(pet_state), encoding="utf-8")

    actions = {
        "version": 1,
        "actions": [
            {
                "id": "feed",
                "label": "Feed",
                "icon": "food",
                "cooldown_seconds": 30,
                "effects": {"hunger": -25.0, "happiness": 5.0, "energy": 3.0, "health": 0.0},
                "triggers_behavior": "eating",
                "animation_duration_ms": 3000,
            },
            {
                "id": "play",
                "label": "Play",
                "icon": "ball",
                "cooldown_seconds": 60,
                "effects": {"happiness": 20.0, "energy": -15.0, "hunger": 5.0, "health": 0.0},
                "triggers_behavior": "playing",
                "animation_duration_ms": 5000,
            },
            {
                "id": "pet",
                "label": "Pet",
                "icon": "hand",
                "cooldown_seconds": 0,
                "effects": {"happiness": 8.0, "hunger": 0.0, "energy": 0.0, "health": 0.0},
                "triggers_behavior": "happy",
                "animation_duration_ms": 2000,
            },
        ],
    }
    (defaults / "actions.json").write_text(json.dumps(actions), encoding="utf-8")

    return defaults


@pytest.fixture
def file_manager(tmp_data_dir: Path, defaults_dir: Path) -> FileManager:
    """Create a FileManager with temporary directories."""
    return FileManager(data_dir=tmp_data_dir, defaults_dir=defaults_dir)


@pytest.fixture
def cache() -> CacheService:
    """Create a fresh CacheService."""
    return CacheService(max_entries=100, default_ttl=30.0)


@pytest.fixture
def pet_state_service(file_manager: FileManager, cache: CacheService) -> PetStateService:
    """Create a PetStateService."""
    return PetStateService(file_manager, cache)


@pytest.fixture
def behavior_service(file_manager: FileManager, pet_state_service: PetStateService) -> BehaviorService:
    """Create a BehaviorService."""
    return BehaviorService(file_manager, pet_state_service)


@pytest.fixture
def interaction_service(file_manager: FileManager) -> InteractionService:
    """Create an InteractionService."""
    return InteractionService(file_manager)


@pytest.fixture
def config_service(file_manager: FileManager, cache: CacheService) -> ConfigService:
    """Create a ConfigService."""
    return ConfigService(file_manager, cache)
