"""Standardized API response wrappers."""

from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class ApiResponse(BaseModel):
    status: str = "ok"
    data: Any = None
    error: str | None = None
    detail: str | None = None


class PaginatedResponse(BaseModel):
    status: str = "ok"
    data: list[Any] = Field(default_factory=list)
    total: int = 0
    limit: int = 50
    offset: int = 0
