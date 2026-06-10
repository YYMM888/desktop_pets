"""Window management routes."""

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.api.deps import get_window_service
from backend.models.api_responses import ApiResponse
from backend.services.window_service import WindowService


class ToggleRequest(BaseModel):
    visible: bool | None = None


class PositionRequest(BaseModel):
    x: int
    y: int


router = APIRouter(prefix="/api/window", tags=["window"])


@router.get("/state", response_model=ApiResponse)
async def get_window_state(
    service: WindowService = Depends(get_window_service),
) -> ApiResponse:
    return ApiResponse(data=service.get_state())


@router.post("/toggle", response_model=ApiResponse)
async def toggle_window(
    body: ToggleRequest,
    service: WindowService = Depends(get_window_service),
) -> ApiResponse:
    state = service.toggle(body.visible)
    return ApiResponse(data=state)


@router.post("/position", response_model=ApiResponse)
async def set_position(
    body: PositionRequest,
    service: WindowService = Depends(get_window_service),
) -> ApiResponse:
    state = service.set_position(body.x, body.y)
    return ApiResponse(data=state)
