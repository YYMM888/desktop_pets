"""Unit tests for WriteQueue."""

import asyncio
import time

import pytest

from backend.core.write_queue import WriteQueue


@pytest.fixture
def write_queue() -> WriteQueue:
    return WriteQueue(debounce_ms=100)


class TestWriteQueue:
    def test_schedule_write(self, write_queue: WriteQueue):
        write_queue.schedule_write("key", {"data": 1})
        assert write_queue.pending_count == 1

    def test_coalesces_rapid_writes(self, write_queue: WriteQueue):
        write_queue.schedule_write("key", {"v": 1})
        write_queue.schedule_write("key", {"v": 2})
        write_queue.schedule_write("key", {"v": 3})
        assert write_queue.pending_count == 1

    def test_flush_sync(self, write_queue: WriteQueue):
        flushed = []
        write_queue.set_flush_callback(lambda k, v: flushed.append((k, v)))

        write_queue.schedule_write("a", {"x": 1})
        write_queue.schedule_write("b", {"x": 2})
        write_queue.flush_sync()

        assert len(flushed) == 2
        assert write_queue.pending_count == 0

    def test_flush_uses_latest_value(self, write_queue: WriteQueue):
        flushed = []
        write_queue.set_flush_callback(lambda k, v: flushed.append((k, v)))

        write_queue.schedule_write("key", {"v": 1})
        write_queue.schedule_write("key", {"v": 2})
        write_queue.schedule_write("key", {"v": 3})
        write_queue.flush_sync()

        assert len(flushed) == 1
        assert flushed[0][1] == {"v": 3}

    def test_multiple_keys(self, write_queue: WriteQueue):
        flushed = {}
        write_queue.set_flush_callback(lambda k, v: flushed.update({k: v}))

        write_queue.schedule_write("a", 1)
        write_queue.schedule_write("b", 2)
        write_queue.flush_sync()

        assert flushed == {"a": 1, "b": 2}

    @pytest.mark.asyncio
    async def test_async_flush_loop(self, write_queue: WriteQueue):
        flushed = []
        write_queue.set_flush_callback(lambda k, v: flushed.append((k, v)))

        await write_queue.start()
        write_queue.schedule_write("key", "value")
        await asyncio.sleep(0.3)
        await write_queue.stop()

        assert len(flushed) >= 1

    @pytest.mark.asyncio
    async def test_stop_flushes_pending(self, write_queue: WriteQueue):
        flushed = []
        write_queue.set_flush_callback(lambda k, v: flushed.append((k, v)))

        write_queue.schedule_write("key", "value")
        await write_queue.start()
        await write_queue.stop()

        assert ("key", "value") in flushed
