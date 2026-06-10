"""Pydantic models for pet state."""

from datetime import datetime
from uuid import uuid4

from pydantic import BaseModel, Field


class PetStats(BaseModel):
    hunger: float = Field(default=20.0, ge=0.0, le=100.0)
    energy: float = Field(default=80.0, ge=0.0, le=100.0)
    happiness: float = Field(default=70.0, ge=0.0, le=100.0)
    health: float = Field(default=100.0, ge=0.0, le=100.0)


class PetInfo(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    name: str = "Pixel"
    species: str = "cat"
    birth_date: datetime | None = Field(default_factory=lambda: datetime.now())
    age_days: int = 0


class BehaviorSnapshot(BaseModel):
    current_state: str = "idle"
    previous_state: str = "idle"
    state_entered_at: datetime | None = Field(default_factory=lambda: datetime.now())
    animation_variant: int = 0


class PetMeta(BaseModel):
    total_interactions: int = 0
    times_fed: int = 0
    times_played: int = 0
    longest_session_minutes: float = 0.0


class PetState(BaseModel):
    version: int = 1
    last_updated: datetime | None = Field(default_factory=lambda: datetime.now())
    pet: PetInfo = Field(default_factory=PetInfo)
    stats: PetStats = Field(default_factory=PetStats)
    behavior: BehaviorSnapshot = Field(default_factory=BehaviorSnapshot)
    meta: PetMeta = Field(default_factory=PetMeta)


class PetStatePatch(BaseModel):
    name: str | None = None
    stats: PetStats | None = None
    behavior_state: str | None = None
