"""Reminder routes."""

from fastapi import APIRouter, Depends

from backend.api.deps import get_reminder_service
from backend.models.api_responses import ApiResponse
from backend.services.reminder_service import ReminderService

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


@router.get("", response_model=ApiResponse)
async def get_reminders(
    service: ReminderService = Depends(get_reminder_service),
) -> ApiResponse:
    reminders = service.get_reminders()
    return ApiResponse(data=reminders)


@router.put("/{reminder_id}", response_model=ApiResponse)
async def update_reminder(
    reminder_id: str,
    body: dict,
    service: ReminderService = Depends(get_reminder_service),
) -> ApiResponse:
    result = service.update_reminder(reminder_id, body)
    return ApiResponse(data=result)
