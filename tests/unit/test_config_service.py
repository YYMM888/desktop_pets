"""Unit tests for ConfigService."""

import pytest

from backend.models.config import AppConfig, ConfigUpdate, PetConfig, WindowConfig
from backend.services.config_service import ConfigService


class TestGetConfig:
    def test_get_config_returns_defaults(self, config_service: ConfigService):
        config = config_service.get_config()
        assert config.version == 1
        assert config.pet.name == "Pixel"
        assert config.server.port == 18721

    def test_get_config_uses_cache(self, config_service: ConfigService):
        c1 = config_service.get_config()
        c2 = config_service.get_config()
        assert c1.pet.name == c2.pet.name


class TestUpdateConfig:
    def test_update_pet_config(self, config_service: ConfigService):
        update = ConfigUpdate(pet=PetConfig(name="Whiskers", species="dog"))
        config = config_service.update_config(update)
        assert config.pet.name == "Whiskers"
        assert config.pet.species == "dog"

    def test_update_window_config(self, config_service: ConfigService):
        update = ConfigUpdate(
            window=WindowConfig(
                always_on_top=False,
                start_minimized=True,
                position_x=200,
                position_y=300,
                width=250,
                height=250,
                opacity=0.8,
            )
        )
        config = config_service.update_config(update)
        assert config.window.always_on_top is False
        assert config.window.position_x == 200

    def test_partial_update(self, config_service: ConfigService):
        update = ConfigUpdate(pet=PetConfig(name="Changed", species="cat"))
        config = config_service.update_config(update)
        assert config.pet.name == "Changed"
        assert config.server.port == 18721  # unchanged

    def test_update_persists(self, config_service: ConfigService):
        update = ConfigUpdate(pet=PetConfig(name="Persistent", species="cat"))
        config_service.update_config(update)

        config_service._cache.clear()
        config = config_service.get_config()
        assert config.pet.name == "Persistent"


class TestResetConfig:
    def test_reset_restores_defaults(self, config_service: ConfigService):
        update = ConfigUpdate(pet=PetConfig(name="Modified", species="cat"))
        config_service.update_config(update)

        config = config_service.reset_config()
        assert config.pet.name == "Pixel"
