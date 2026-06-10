"""FastAPI application factory with lifespan management."""

from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.api.router import api_router
from backend.core.constants import APP_NAME, APP_VERSION, DATA_DIR
from backend.core.exceptions import (
    CooldownActiveError,
    DesktopPetError,
    FileCorruptedError,
    InvalidStateTransitionError,
)
from backend.core.logger import get_logger, setup_logging
from backend.core.scheduler import Scheduler
from backend.services.config_service import ConfigService
from backend.services.pet_state_service import PetStateService
from backend.api.deps import (
    get_config_service,
    get_file_manager,
    get_cache_service,
    get_pet_state_service,
)

logger = get_logger("main")

_scheduler: Scheduler | None = None


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    global _scheduler

    setup_logging()
    logger.info(f"{APP_NAME} v{APP_VERSION} starting")

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    fm = get_file_manager()
    fm.ensure_defaults("config.json")
    fm.ensure_defaults("pet_state.json")
    fm.ensure_defaults("actions.json")

    config_service = get_config_service()
    config = config_service.get_config()

    pet_state_service = get_pet_state_service()

    _scheduler = Scheduler()

    async def decay_tick() -> None:
        cfg = config_service.get_config()
        pet_state_service.apply_decay(
            hunger_rate=cfg.behavior.hunger_rate,
            energy_rate=cfg.behavior.energy_rate,
            happiness_rate=cfg.behavior.happiness_rate,
        )

    _scheduler.add_task("decay", config.behavior.decay_interval_seconds, decay_tick)
    await _scheduler.start_all()

    logger.info("Application ready")
    yield

    logger.info("Shutting down")
    if _scheduler:
        await _scheduler.stop_all()
    logger.info("Shutdown complete")


def create_app() -> FastAPI:
    app = FastAPI(
        title=APP_NAME,
        version=APP_VERSION,
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router)

    @app.exception_handler(CooldownActiveError)
    async def cooldown_handler(request: Request, exc: CooldownActiveError) -> JSONResponse:
        return JSONResponse(
            status_code=429,
            content={"status": "error", "error": str(exc), "detail": exc.detail},
        )

    @app.exception_handler(InvalidStateTransitionError)
    async def transition_handler(request: Request, exc: InvalidStateTransitionError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content={"status": "error", "error": str(exc), "detail": exc.detail},
        )

    @app.exception_handler(FileCorruptedError)
    async def corrupt_handler(request: Request, exc: FileCorruptedError) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "error": str(exc), "detail": exc.detail},
        )

    @app.exception_handler(DesktopPetError)
    async def generic_handler(request: Request, exc: DesktopPetError) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "error": str(exc), "detail": exc.detail},
        )

    frontend_dist = Path(__file__).parent.parent / "frontend" / "dist"
    if frontend_dist.exists():
        app.mount("/", StaticFiles(directory=str(frontend_dist), html=True), name="frontend")

    return app
