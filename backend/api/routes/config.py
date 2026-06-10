"""Configuration routes."""

from fastapi import APIRouter, Depends

from backend.api.deps import get_config_service
from backend.models.api_responses import ApiResponse
from backend.models.config import ConfigUpdate
from backend.services.config_service import ConfigService

router = APIRouter(prefix="/api/config", tags=["config"])


@router.get("", response_model=ApiResponse)
async def get_config(
    service: ConfigService = Depends(get_config_service),
) -> ApiResponse:
    config = service.get_config()
    return ApiResponse(data=config.model_dump(mode="json"))


@router.put("", response_model=ApiResponse)
async def update_config(
    body: ConfigUpdate,
    service: ConfigService = Depends(get_config_service),
) -> ApiResponse:
    config = service.update_config(body)
    return ApiResponse(data=config.model_dump(mode="json"))


@router.post("/reset", response_model=ApiResponse)
async def reset_config(
    service: ConfigService = Depends(get_config_service),
) -> ApiResponse:
    config = service.reset_config()
    return ApiResponse(data=config.model_dump(mode="json"))
