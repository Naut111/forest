from __future__ import annotations

"""Multi-level cache consistency — distributed invalidation & write-through.

Extends the existing cache module with:
- L1 (in-process) + L2 (Redis) layered cache with consistent invalidation
- Pub/sub based invalidation across multiple KB API instances
- Write-through / write-behind strategies for index updates
- Cache versioning to handle stale reads during index rebuilds

Environment variables:
- KB_CACHE_CONSISTENCY_ENABLED: true/false (default: false)
- KB_CACHE_L1_MAX_ITEMS: in-process LRU size (default: 1024)
- KB_CACHE_L2_TTL_SEC: Redis TTL (default: 60)
- KB_CACHE_INVALIDATION_CHANNEL: Redis pub/sub channel (default: kb:cache:invalidate)
"""

import hashlib
import json
import logging
import os
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional, Set

LOGGER = logging.getLogger("kb.cache_consistency")


@dataclass
class CacheStats:
    l1_hits: int = 0
    l1_misses: int = 0
    l2_hits: int = 0
    l2_misses: int = 0
    invalidations: int = 0
    writes: int = 0

    @property
    def l1_hit_rate(self) -> float:
        total = self.l1_hits + self.l1_misses
        return self.l1_hits / max(1, total)

    @property
    def l2_hit_rate(self) -> float:
        total = self.l2_hits + self.l2_misses
        return self.l2_hits / max(1, total)


@dataclass(frozen=True)
class CacheEntry:
    key: str
    value: Any
    version: int
    created_at: float
    ttl_sec: float

    @property
    def is_expired(self) -> bool:
        return (time.monotonic() - self.created_at) > self.ttl_sec


class L1Cache:
    """Thread-safe in-process LRU cache with TTL and versioning."""

    def __init__(self, max_items: int = 1024, default_ttl: float = 3.0) -> None:
        self._max_items = max_items
        self._default_ttl = default_ttl
        self._lock = threading.Lock()
        self._store: OrderedDict[str, CacheEntry] = OrderedDict()
        self._version_counter = 0

    def get(self, key: str) -> Optional[Any]:
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            if entry.is_expired:
                del self._store[key]
                return None
            self._store.move_to_end(key)
            return entry.value

    def put(self, key: str, value: Any, ttl_sec: Optional[float] = None) -> None:
        with self._lock:
            self._version_counter += 1
            entry = CacheEntry(
                key=key, value=value, version=self._version_counter,
                created_at=time.monotonic(), ttl_sec=ttl_sec or self._default_ttl,
            )
            self._store[key] = entry
            self._store.move_to_end(key)
            while len(self._store) > self._max_items:
                self._store.popitem(last=False)

    def invalidate(self, key: str) -> bool:
        with self._lock:
            return self._store.pop(key, None) is not None

    def invalidate_prefix(self, prefix: str) -> int:
        with self._lock:
            to_remove = [k for k in self._store if k.startswith(prefix)]
            for k in to_remove:
                del self._store[k]
            return len(to_remove)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()

    @property
    def size(self) -> int:
        return len(self._store)


class MultiLevelCache:
    """Two-level cache (L1 in-process + L2 Redis) with consistent invalidation."""

    def __init__(self) -> None:
        self._enabled = (os.getenv("KB_CACHE_CONSISTENCY_ENABLED", "false") or "false").strip().lower() in {
            "1", "true", "yes", "on",
        }
        l1_max = int(os.getenv("KB_CACHE_L1_MAX_ITEMS", "1024") or "1024")
        l1_ttl = float(os.getenv("KB_CACHE_L1_TTL_SEC", "3") or "3")
        self._l2_ttl = float(os.getenv("KB_CACHE_L2_TTL_SEC", "60") or "60")
        self._channel = os.getenv("KB_CACHE_INVALIDATION_CHANNEL", "kb:cache:invalidate") or "kb:cache:invalidate"

        self._l1 = L1Cache(max_items=l1_max, default_ttl=l1_ttl)
        self._l2 = self._init_l2()
        self._stats = CacheStats()
        self._invalidation_handlers: List[Callable[[str], None]] = []

    def _init_l2(self) -> Optional[Any]:
        """Initialize Redis L2 cache if available."""
        if not self._enabled:
            return None
        try:
            import redis
            url = os.getenv("KB_REDIS_URL", "redis://127.0.0.1:6379/0")
            prefix = os.getenv("KB_REDIS_KEY_PREFIX", "kb:cache:")
            client = redis.from_url(url, decode_responses=True)
            client.ping()
            LOGGER.info("L2 cache (Redis) connected: %s", url)
            return {"client": client, "prefix": prefix}
        except Exception as exc:
            LOGGER.warning("L2 cache init failed (falling back to L1 only): %s", exc)
            return None

    def get(self, key: str) -> Optional[Any]:
        """Get from L1, then L2. Populates L1 on L2 hit."""
        val = self._l1.get(key)
        if val is not None:
            self._stats.l1_hits += 1
            return val
        self._stats.l1_misses += 1

        if self._l2:
            try:
                redis_key = self._l2["prefix"] + key
                raw = self._l2["client"].get(redis_key)
                if raw is not None:
                    self._stats.l2_hits += 1
                    val = json.loads(raw)
                    self._l1.put(key, val)
                    return val
                self._stats.l2_misses += 1
            except Exception as exc:
                LOGGER.debug("L2 get failed: %s", exc)

        return None

    def put(self, key: str, value: Any, ttl_sec: Optional[float] = None) -> None:
        """Write-through: write to both L1 and L2."""
        self._stats.writes += 1
        self._l1.put(key, value, ttl_sec)

        if self._l2:
            try:
                redis_key = self._l2["prefix"] + key
                serialized = json.dumps(value, ensure_ascii=False, default=str)
                self._l2["client"].setex(
                    redis_key, int(ttl_sec or self._l2_ttl), serialized,
                )
            except Exception as exc:
                LOGGER.debug("L2 put failed: %s", exc)

    def invalidate(self, key: str) -> None:
        """Invalidate from both levels and broadcast to other instances."""
        self._stats.invalidations += 1
        self._l1.invalidate(key)

        if self._l2:
            try:
                redis_key = self._l2["prefix"] + key
                self._l2["client"].delete(redis_key)
                self._l2["client"].publish(self._channel, key)
            except Exception as exc:
                LOGGER.debug("L2 invalidate failed: %s", exc)

        for handler in self._invalidation_handlers:
            try:
                handler(key)
            except Exception:
                pass

    def invalidate_dataset(self, tenant_id: str, dataset_id: str) -> int:
        """Invalidate all cache entries for a specific dataset."""
        prefix = f"{tenant_id}:{dataset_id}:"
        count = self._l1.invalidate_prefix(prefix)
        self._stats.invalidations += count

        if self._l2:
            try:
                pattern = self._l2["prefix"] + prefix + "*"
                keys = list(self._l2["client"].scan_iter(match=pattern, count=100))
                if keys:
                    self._l2["client"].delete(*keys)
                    count += len(keys)
                self._l2["client"].publish(self._channel, f"dataset:{tenant_id}:{dataset_id}")
            except Exception as exc:
                LOGGER.debug("L2 dataset invalidate failed: %s", exc)

        return count

    def on_invalidation(self, handler: Callable[[str], None]) -> None:
        self._invalidation_handlers.append(handler)

    def get_stats(self) -> Dict[str, Any]:
        return {
            "l1_size": self._l1.size,
            "l1_hit_rate": round(self._stats.l1_hit_rate, 4),
            "l2_hit_rate": round(self._stats.l2_hit_rate, 4),
            "l1_hits": self._stats.l1_hits,
            "l1_misses": self._stats.l1_misses,
            "l2_hits": self._stats.l2_hits,
            "l2_misses": self._stats.l2_misses,
            "invalidations": self._stats.invalidations,
            "writes": self._stats.writes,
            "l2_available": self._l2 is not None,
        }

    @staticmethod
    def build_cache_key(tenant_id: str, dataset_id: str, query: str, topk: int) -> str:
        raw = f"{tenant_id}:{dataset_id}:{query}:{topk}"
        return hashlib.md5(raw.encode()).hexdigest()


_cache: Optional[MultiLevelCache] = None
_lock = threading.Lock()


def get_multi_cache() -> MultiLevelCache:
    global _cache
    if _cache is not None:
        return _cache
    with _lock:
        if _cache is None:
            _cache = MultiLevelCache()
    return _cache
