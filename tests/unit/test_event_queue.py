"""Unit tests for EventQueue."""

import asyncio
import time

import pytest

from backend.core.event_queue import EventQueue


@pytest.fixture
def event_queue() -> EventQueue:
    return EventQueue(max_size=10, dedup_window_ms=200)


class TestEventQueueEnqueue:
    @pytest.mark.asyncio
    async def test_enqueue_returns_true(self, event_queue: EventQueue):
        result = await event_queue.enqueue("click", {"x": 1})
        assert result is True

    @pytest.mark.asyncio
    async def test_dedup_same_event_within_window(self, event_queue: EventQueue):
        await event_queue.enqueue("click", {"x": 1})
        result = await event_queue.enqueue("click", {"x": 2})
        assert result is False

    @pytest.mark.asyncio
    async def test_different_events_not_deduped(self, event_queue: EventQueue):
        await event_queue.enqueue("click", {"x": 1})
        result = await event_queue.enqueue("drag", {"x": 2})
        assert result is True

    @pytest.mark.asyncio
    async def test_same_event_after_window(self, event_queue: EventQueue):
        await event_queue.enqueue("click", {"x": 1})
        await asyncio.sleep(0.25)
        result = await event_queue.enqueue("click", {"x": 2})
        assert result is True

    @pytest.mark.asyncio
    async def test_queue_size(self, event_queue: EventQueue):
        await event_queue.enqueue("a", {})
        assert event_queue.size == 1


class TestEventQueueConsumer:
    @pytest.mark.asyncio
    async def test_consumer_processes_events(self, event_queue: EventQueue):
        received = []

        async def handler(event):
            received.append(event)

        await event_queue.start_consumer(handler)
        await event_queue.enqueue("test", {"data": 1})
        await asyncio.sleep(0.5)
        await event_queue.stop()

        assert len(received) == 1
        assert received[0]["event_type"] == "test"

    @pytest.mark.asyncio
    async def test_consumer_stop(self, event_queue: EventQueue):
        async def handler(event):
            pass

        await event_queue.start_consumer(handler)
        await event_queue.stop()
        # Should not hang
