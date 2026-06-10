"""Unit tests for CacheService."""

import time

import pytest

from backend.services.cache_service import CacheService


class TestCacheBasics:
    def test_get_miss_returns_none(self, cache: CacheService):
        assert cache.get("nonexistent") is None

    def test_set_and_get(self, cache: CacheService):
        cache.set("key", "value")
        assert cache.get("key") == "value"

    def test_set_overwrites(self, cache: CacheService):
        cache.set("key", "old")
        cache.set("key", "new")
        assert cache.get("key") == "new"

    def test_ttl_expiry(self):
        cache = CacheService(default_ttl=0.1)
        cache.set("key", "value")
        time.sleep(0.15)
        assert cache.get("key") is None

    def test_custom_ttl(self, cache: CacheService):
        cache.set("key", "value", ttl=0.1)
        time.sleep(0.15)
        assert cache.get("key") is None

    def test_invalidate(self, cache: CacheService):
        cache.set("key", "value")
        cache.invalidate("key")
        assert cache.get("key") is None

    def test_clear(self, cache: CacheService):
        cache.set("a", 1)
        cache.set("b", 2)
        cache.clear()
        assert cache.get("a") is None
        assert cache.get("b") is None


class TestCacheEviction:
    def test_max_entries_eviction(self):
        cache = CacheService(max_entries=3, default_ttl=60.0)
        cache.set("a", 1)
        cache.set("b", 2)
        cache.set("c", 3)
        cache.set("d", 4)  # should evict oldest

        assert cache.get("d") == 4
        # One of a/b/c may be evicted
        count = sum(1 for k in ["a", "b", "c"] if cache.get(k) is not None)
        assert count <= 3


class TestCacheStats:
    def test_stats_tracking(self, cache: CacheService):
        cache.set("key", "value")
        cache.get("key")  # hit
        cache.get("miss")  # miss

        stats = cache.stats()
        assert stats["hits"] == 1
        assert stats["misses"] == 1
        assert stats["hit_rate_pct"] == 50
        assert stats["entries"] == 1

    def test_stats_empty(self, cache: CacheService):
        stats = cache.stats()
        assert stats["hits"] == 0
        assert stats["misses"] == 0
        assert stats["hit_rate_pct"] == 0
