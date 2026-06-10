"""Pet state routes."""

from fastapi import APIRouter, Depends

from backend.api.deps import get_pet_state_service
from backend.models.api_responses import ApiResponse
from backend.models.pet_state import PetState, PetStatePatch
from backend.services.pet_state_service import PetStateService

router = APIRouter(prefix="/api/pet", tags=["pet"])


@router.get("/state", response_model=ApiResponse)
async def get_state(
    service: PetStateService = Depends(get_pet_state_service),
) -> ApiResponse:
    state = service.get_state()
    return ApiResponse(data=state.model_dump(mode="json"))


@router.put("/state", response_model=ApiResponse)
async def replace_state(
    body: PetState,
    service: PetStateService = Depends(get_pet_state_service),
) -> ApiResponse:
    state = service.replace_state(body)
    return ApiResponse(data=state.model_dump(mode="json"))


@router.patch("/state", response_model=ApiResponse)
async def patch_state(
    body: PetStatePatch,
    service: PetStateService = Depends(get_pet_state_service),
) -> ApiResponse:
    state = service.update_state(body)
    return ApiResponse(data=state.model_dump(mode="json"))


@router.post("/reset", response_model=ApiResponse)
async def reset_state(
    service: PetStateService = Depends(get_pet_state_service),
) -> ApiResponse:
    state = service.reset_state()
    return ApiResponse(data=state.model_dump(mode="json"))
