"""Pydantic models for application configuration."""

from pydantic import BaseModel, Field


class PetConfig(BaseModel):
    name: str = "Pixel"
    species: str = "cat"


class WindowConfig(BaseModel):
    always_on_top: bool = True
    start_minimized: bool = False
    position_x: int = 100
    position_y: int = 100
    width: int = 200
    height: int = 200
    opacity: float = 1.0


class BehaviorConfig(BaseModel):
    decay_interval_seconds: int = 60
    hunger_rate: float = 0.5
    energy_rate: float = -0.3
    happiness_rate: float = -0.2


class StorageConfig(BaseModel):
    data_dir: str = "./user_data"
    max_interaction_records: int = 50000
    log_retention_days: int = 7
    backup_count: int = 10


class ServerConfig(BaseModel):
    host: str = "127.0.0.1"
    port: int = 18721


class AppConfig(BaseModel):
    version: int = 1
    pet: PetConfig = Field(default_factory=PetConfig)
    window: WindowConfig = Field(default_factory=WindowConfig)
    behavior: BehaviorConfig = Field(default_factory=BehaviorConfig)
    storage: StorageConfig = Field(default_factory=StorageConfig)
    server: ServerConfig = Field(default_factory=ServerConfig)


class ConfigUpdate(BaseModel):
    pet: PetConfig | None = None
    window: WindowConfig | None = None
    behavior: BehaviorConfig | None = None
