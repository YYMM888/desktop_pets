"""Interaction routes."""

from fastapi import APIRouter, Depends, Query
from datetime import datetime

from backend.api.deps import get_interaction_service
from backend.models.api_responses import ApiResponse
from backend.models.interaction import InteractionEventCreate, InteractionQuery
from backend.services.interaction_service import InteractionService

router = APIRouter(prefix="/api/interactions", tags=["interactions"])


@router.post("", response_model=ApiResponse)
async def create_interaction(
    body: InteractionEventCreate,
    service: InteractionService = Depends(get_interaction_service),
) -> ApiResponse:
    record = service.record_interaction(body)
    return ApiResponse(data=record.model_dump(mode="json"))


@router.get("", response_model=ApiResponse)
async def query_interactions(
    event_type: str | None = Query(None),
    since: datetime | None = Query(None),
    until: datetime | None = Query(None),
    limit: int = Query(50, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    service: InteractionService = Depends(get_interaction_service),
) -> ApiResponse:
    query = InteractionQuery(
        event_type=event_type,
        since=since,
        until=until,
        limit=limit,
        offset=offset,
    )
    result = service.query_interactions(query)
    return ApiResponse(data=result.model_dump(mode="json"))


@router.get("/stats", response_model=ApiResponse)
async def get_stats(
    service: InteractionService = Depends(get_interaction_service),
) -> ApiResponse:
    stats = service.get_stats()
    return ApiResponse(data=stats.model_dump(mode="json"))
