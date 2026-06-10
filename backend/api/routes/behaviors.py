"""Behavior routes."""

from fastapi import APIRouter, Depends

from backend.api.deps import get_behavior_service
from backend.models.api_responses import ApiResponse
from backend.models.behavior import BehaviorTrigger
from backend.services.behavior_service import BehaviorService

router = APIRouter(prefix="/api/pet", tags=["behavior"])


@router.get("/behavior", response_model=ApiResponse)
async def get_behavior(
    service: BehaviorService = Depends(get_behavior_service),
) -> ApiResponse:
    info = service.get_current_behavior()
    return ApiResponse(data=info.model_dump(mode="json"))


@router.post("/behavior/trigger", response_model=ApiResponse)
async def trigger_behavior(
    body: BehaviorTrigger,
    service: BehaviorService = Depends(get_behavior_service),
) -> ApiResponse:
    transition = service.trigger_action(body)
    return ApiResponse(data=transition.model_dump(mode="json"))


@router.get("/actions", response_model=ApiResponse)
async def get_actions(
    service: BehaviorService = Depends(get_behavior_service),
) -> ApiResponse:
    actions = service.get_actions()
    return ApiResponse(data=[a.model_dump(mode="json") for a in actions])
