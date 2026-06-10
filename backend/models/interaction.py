"""Pydantic models for interaction events."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class Position(BaseModel):
    x: float
    y: float


class InteractionEventCreate(BaseModel):
    event_type: str
    event_subtype: str | None = None
    position: Position | None = None
    duration_ms: int | None = None
    action_id: str | None = None


class InteractionRecord(BaseModel):
    id: int
    timestamp: datetime = Field(default_factory=lambda: datetime.now())
    event_type: str
    event_subtype: str | None = None
    position: Position | None = None
    duration_ms: int | None = None
    action_id: str | None = None
    state_before: dict[str, Any] | None = None
    state_after: dict[str, Any] | None = None
    session_id: str | None = None


class InteractionQuery(BaseModel):
    event_type: str | None = None
    since: datetime | None = None
    until: datetime | None = None
    limit: int = 50
    offset: int = 0


class PaginatedResult(BaseModel):
    items: list[InteractionRecord]
    total: int
    limit: int
    offset: int


class InteractionStats(BaseModel):
    total_count: int = 0
    by_type: dict[str, int] = Field(default_factory=dict)
    last_interaction: datetime | None = None
