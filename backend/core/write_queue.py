"""Debounced write queue that coalesces rapid writes."""

import asyncio
import time
from typing import Any, Callable

from backend.core.constants import WRITE_DEBOUNCE_MS
from backend.core.logger import get_logger

logger = get_logger("write_queue")


class WriteQueue:
    """Coalesces rapid writes to the same key, flushing after a debounce window."""

    def __init__(self, debounce_ms: float = WRITE_DEBOUNCE_MS) -> None:
        self._debounce_ms = debounce_ms
        self._pending: dict[str, Any] = {}
        self._timestamps: dict[str, float] = {}
        self._flush_callback: Callable[[str, Any], None] | None = None
        self._running = False
        self._task: asyncio.Task | None = None

    def set_flush_callback(self, callback: Callable[[str, Any], None]) -> None:
        self._flush_callback = callback

    def schedule_write(self, key: str, data: Any) -> None:
        """Schedule a write. If a write for this key is already pending, replace it."""
        self._pending[key] = data
        self._timestamps[key] = time.monotonic() * 1000

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._flush_loop())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
        self.flush_sync()

    def flush_sync(self) -> None:
        """Flush all pending writes synchronously."""
        if not self._flush_callback:
            return

        keys = list(self._pending.keys())
        for key in keys:
            data = self._pending.pop(key, None)
            self._timestamps.pop(key, None)
            if data is not None:
                try:
                    self._flush_callback(key, data)
                except Exception as e:
                    logger.error(f"Flush error for {key}: {e}")

    async def _flush_loop(self) -> None:
        while self._running:
            await asyncio.sleep(self._debounce_ms / 1000.0)
            self._flush_due()

    def _flush_due(self) -> None:
        if not self._flush_callback:
            return

        now = time.monotonic() * 1000
        due_keys = [
            k for k, ts in self._timestamps.items()
            if (now - ts) >= self._debounce_ms
        ]

        for key in due_keys:
            data = self._pending.pop(key, None)
            self._timestamps.pop(key, None)
            if data is not None:
                try:
                    self._flush_callback(key, data)
                except Exception as e:
                    logger.error(f"Flush error for {key}: {e}")

    @property
    def pending_count(self) -> int:
        return len(self._pending)
