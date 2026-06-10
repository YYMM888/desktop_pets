"""Configuration service with defaults management."""

from backend.core.constants import CONFIG_FILE
from backend.core.file_manager import FileManager
from backend.core.logger import get_logger
from backend.models.config import AppConfig, ConfigUpdate
from backend.services.cache_service import CacheService

logger = get_logger("config_service")

CACHE_KEY = "config"


class ConfigService:
    """Manages application configuration with deep-merge over defaults."""

    def __init__(self, file_manager: FileManager, cache: CacheService) -> None:
        self._fm = file_manager
        self._cache = cache

    def get_config(self) -> AppConfig:
        cached = self._cache.get(CACHE_KEY)
        if cached is not None:
            return cached

        data = self._fm.read_json(CONFIG_FILE)
        if data is None:
            data = self._fm.ensure_defaults(CONFIG_FILE)

        config = AppConfig.model_validate(data)
        self._cache.set(CACHE_KEY, config, ttl=60.0)
        return config

    def update_config(self, update: ConfigUpdate) -> AppConfig:
        config = self.get_config()

        if update.pet is not None:
            config.pet = update.pet
        if update.window is not None:
            config.window = update.window
        if update.behavior is not None:
            config.behavior = update.behavior

        self._persist(config)
        return config

    def reset_config(self) -> AppConfig:
        self._fm.delete_file(CONFIG_FILE)
        data = self._fm.ensure_defaults(CONFIG_FILE)
        config = AppConfig.model_validate(data)
        self._cache.set(CACHE_KEY, config, ttl=60.0)
        return config

    def _persist(self, config: AppConfig) -> None:
        self._fm.write_json(CONFIG_FILE, config.model_dump(mode="json"))
        self._cache.set(CACHE_KEY, config, ttl=60.0)
