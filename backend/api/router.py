"""Central router aggregating all sub-routers."""

from fastapi import APIRouter

from backend.api.routes import (
    behaviors,
    config,
    interactions,
    pet_state,
    reminders,
    system,
    window,
)

api_router = APIRouter()

api_router.include_router(system.router)
api_router.include_router(pet_state.router)
api_router.include_router(behaviors.router)
api_router.include_router(interactions.router)
api_router.include_router(reminders.router)
api_router.include_router(config.router)
api_router.include_router(window.router)
