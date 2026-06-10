"""Async event queue with deduplication."""

import asyncio
import time
from typing import Any, Callable, Coroutine

from backend.core.constants import EVENT_DEDUP_WINDOW_MS, EVENT_QUEUE_MAX_SIZE
from backend.core.logger import get_logger

logger = get_logger("event_queue")


class EventQueue:
    """Async queue with configurable dedup window and max size."""

    def __init__(
        self,
        max_size: int = EVENT_QUEUE_MAX_SIZE,
        dedup_window_ms: float = EVENT_DEDUP_WINDOW_MS,
    ) -> None:
        self._queue: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=max_size)
        self._dedup_window_ms = dedup_window_ms
        self._last_events: dict[str, float] = {}
        self._running = False
        self._consumer_task: asyncio.Task | None = None

    async def enqueue(self, event_type: str, data: dict[str, Any]) -> bool:
        """Enqueue an event. Returns False if deduped or queue full."""
        now = time.monotonic() * 1000
        last_time = self._last_events.get(event_type, 0.0)

        if (now - last_time) < self._dedup_window_ms:
            return False

        self._last_events[event_type] = now

        if self._queue.full():
            try:
                self._queue.get_nowait()
            except asyncio.QueueEmpty:
                pass

        await self._queue.put({"event_type": event_type, "data": data, "timestamp": now})
        return True

    async def start_consumer(
        self, handler: Callable[[dict[str, Any]], Coroutine[Any, Any, None]]
    ) -> None:
        """Start the background consumer coroutine."""
        self._running = True
        self._consumer_task = asyncio.create_task(self._consume(handler))

    async def stop(self) -> None:
        """Stop the consumer and drain remaining events."""
        self._running = False
        if self._consumer_task:
            self._consumer_task.cancel()
            try:
                await self._consumer_task
            except asyncio.CancelledError:
                pass

    async def _consume(
        self, handler: Callable[[dict[str, Any]], Coroutine[Any, Any, None]]
    ) -> None:
        while self._running:
            try:
                event = await asyncio.wait_for(self._queue.get(), timeout=1.0)
                await handler(event)
            except asyncio.TimeoutError:
                continue
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Event handler error: {e}")

    @property
    def size(self) -> int:
        return self._queue.qsize()
