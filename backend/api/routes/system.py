"""System routes (health, shutdown)."""

import time

from fastapi import APIRouter

from backend.core.constants import APP_VERSION
from backend.models.api_responses import ApiResponse

router = APIRouter(prefix="/api", tags=["system"])

_start_time = time.monotonic()


@router.get("/health", response_model=ApiResponse)
async def health_check() -> ApiResponse:
    uptime = time.monotonic() - _start_time
    return ApiResponse(data={
        "status": "healthy",
        "version": APP_VERSION,
        "uptime_seconds": round(uptime, 1),
    })


@router.post("/shutdown", response_model=ApiResponse)
async def shutdown() -> ApiResponse:
    import asyncio
    from backend.infrastructure.shutdown import request_shutdown

    asyncio.get_event_loop().call_soon(request_shutdown)
    return ApiResponse(data={"status": "shutting_down"})
