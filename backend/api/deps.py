"""FastAPI dependency injection providers."""

from functools import lru_cache
from pathlib import Path

from backend.core.constants import DATA_DIR, DEFAULTS_DIR
from backend.core.file_manager import FileManager
from backend.services.behavior_service import BehaviorService
from backend.services.cache_service import CacheService
from backend.services.config_service import ConfigService
from backend.services.interaction_service import InteractionService
from backend.services.pet_state_service import PetStateService
from backend.services.reminder_service import ReminderService
from backend.services.window_service import WindowService


@lru_cache()
def get_file_manager() -> FileManager:
    return FileManager(data_dir=DATA_DIR, defaults_dir=DEFAULTS_DIR)


@lru_cache()
def get_cache_service() -> CacheService:
    return CacheService()


@lru_cache()
def get_pet_state_service() -> PetStateService:
    return PetStateService(get_file_manager(), get_cache_service())


@lru_cache()
def get_behavior_service() -> BehaviorService:
    return BehaviorService(get_file_manager(), get_pet_state_service())


@lru_cache()
def get_interaction_service() -> InteractionService:
    return InteractionService(get_file_manager())


@lru_cache()
def get_config_service() -> ConfigService:
    return ConfigService(get_file_manager(), get_cache_service())


@lru_cache()
def get_reminder_service() -> ReminderService:
    return ReminderService(get_file_manager())


@lru_cache()
def get_window_service() -> WindowService:
    return WindowService()
