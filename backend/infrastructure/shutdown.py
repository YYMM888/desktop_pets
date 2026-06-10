"""Graceful shutdown coordinator."""

import asyncio
import threading

from backend.core.logger import get_logger

logger = get_logger("shutdown")

_shutdown_event = threading.Event()
_callbacks: list = []


def request_shutdown() -> None:
    """Signal that the application should shut down."""
    logger.info("Shutdown requested")
    _shutdown_event.set()
    for cb in _callbacks:
        try:
            cb()
        except Exception as e:
            logger.error(f"Shutdown callback error: {e}")


def on_shutdown(callback) -> None:
    """Register a callback to run on shutdown."""
    _callbacks.append(callback)


def is_shutting_down() -> bool:
    return _shutdown_event.is_set()


def wait_for_shutdown(timeout: float | None = None) -> bool:
    """Block until shutdown is requested. Returns True if shutdown signaled."""
    return _shutdown_event.wait(timeout=timeout)
