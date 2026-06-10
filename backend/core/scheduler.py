"""Periodic scheduler for state decay, write flush, and backups."""

import asyncio
from typing import Callable, Coroutine, Any

from backend.core.logger import get_logger

logger = get_logger("scheduler")


class PeriodicTask:
    """A single periodic task that runs at a fixed interval."""

    def __init__(
        self,
        name: str,
        interval_seconds: float,
        callback: Callable[[], Coroutine[Any, Any, None]],
    ) -> None:
        self.name = name
        self.interval_seconds = interval_seconds
        self.callback = callback
        self._task: asyncio.Task | None = None
        self._running = False

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._run())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    async def _run(self) -> None:
        while self._running:
            await asyncio.sleep(self.interval_seconds)
            if not self._running:
                break
            try:
                await self.callback()
            except Exception as e:
                logger.error(f"Scheduler task '{self.name}' error: {e}")


class Scheduler:
    """Manages multiple periodic tasks."""

    def __init__(self) -> None:
        self._tasks: list[PeriodicTask] = []

    def add_task(
        self,
        name: str,
        interval_seconds: float,
        callback: Callable[[], Coroutine[Any, Any, None]],
    ) -> None:
        task = PeriodicTask(name, interval_seconds, callback)
        self._tasks.append(task)

    async def start_all(self) -> None:
        for task in self._tasks:
            await task.start()
        logger.info(f"Scheduler started {len(self._tasks)} tasks")

    async def stop_all(self) -> None:
        for task in self._tasks:
            await task.stop()
        logger.info("Scheduler stopped all tasks")
