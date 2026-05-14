"""Tests for cache abstraction layer (InProcessBackend and interface)."""

from __future__ import annotations

import time

from app.core.cache import CacheBackend, InProcessBackend, TTLCache


class TestInProcessBackend:
    def test_get_set(self):
        cache = InProcessBackend(max_items=100)
        cache.set("k1", {"v": 1}, ttl_sec=10)
        assert cache.get("k1") == {"v": 1}

    def test_ttl_expiry(self):
        cache = InProcessBackend(max_items=100)
        cache.set("k1", {"v": 1}, ttl_sec=0.05)
        assert cache.get("k1") == {"v": 1}
        time.sleep(0.06)
        assert cache.get("k1") is None

    def test_lru_eviction(self):
        cache = InProcessBackend(max_items=3)
        cache.set("a", {"v": "a"}, ttl_sec=60)
        cache.set("b", {"v": "b"}, ttl_sec=60)
        cache.set("c", {"v": "c"}, ttl_sec=60)
        cache.set("d", {"v": "d"}, ttl_sec=60)
        assert cache.get("a") is None
        assert cache.get("d") == {"v": "d"}

    def test_invalidate_by_prefix(self):
        cache = InProcessBackend(max_items=100)
        cache.set("tenant_1:query_a", {"v": 1}, ttl_sec=60)
        cache.set("tenant_1:query_b", {"v": 2}, ttl_sec=60)
        cache.set("tenant_2:query_a", {"v": 3}, ttl_sec=60)
        count = cache.invalidate_by_prefix("tenant_1")
        assert count == 2
        assert cache.get("tenant_1:query_a") is None
        assert cache.get("tenant_2:query_a") == {"v": 3}

    def test_clear(self):
        cache = InProcessBackend(max_items=100)
        cache.set("a", {"v": 1}, ttl_sec=60)
        cache.set("b", {"v": 2}, ttl_sec=60)
        count = cache.clear()
        assert count == 2
        assert cache.get("a") is None

    def test_implements_abstract_interface(self):
        cache = InProcessBackend(max_items=10)
        assert isinstance(cache, CacheBackend)

    def test_ttlcache_alias(self):
        assert TTLCache is InProcessBackend


class TestRedisBackendInterface:
    """Verify the RedisBackend class conforms to the CacheBackend interface
    without requiring an actual Redis server."""

    def test_redis_backend_is_subclass(self):
        from app.core.cache import RedisBackend
        assert issubclass(RedisBackend, CacheBackend)
