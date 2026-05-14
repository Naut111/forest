from __future__ import annotations

"""Search result cache with pluggable backend.

Supports two backends controlled by KB_CACHE_BACKEND:
- "inprocess" (default): Thread-safe in-process LRU-TTL cache.
- "redis": Redis-backed cache for multi-instance deployments.

The public API (cached_search_get, cached_search_set, invalidate_cache_for_dataset)
remains stable regardless of which backend is active.

Redis environment variables (only used when KB_CACHE_BACKEND=redis):
- KB_REDIS_URL: Redis connection URL (default: redis://127.0.0.1:6379/0)
- KB_REDIS_KEY_PREFIX: Namespace prefix for cache keys (default: "kb:cache:")
"""

import abc
import json
import logging
import os
import threading
import time
from collections import OrderedDict
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple

LOGGER = logging.getLogger("kb.cache")


@dataclass(frozen=True)
class CacheConfig:
    enabled: bool
    ttl_sec: float
    max_items: int
    backend: str


def _load_cache_config() -> CacheConfig:
    enabled = (os.getenv("KB_SEARCH_CACHE_ENABLED", "") or "true").strip().lower() in {"1", "true", "yes", "on"}
    ttl_sec = float(os.getenv("KB_SEARCH_CACHE_TTL_SEC", "3") or "3")
    max_items = int(os.getenv("KB_SEARCH_CACHE_MAX_ITEMS", "2048") or "2048")
    ttl_sec = max(0.0, min(ttl_sec, 3600.0))
    max_items = max(64, min(max_items, 200000))
    backend = (os.getenv("KB_CACHE_BACKEND", "inprocess") or "inprocess").strip().lower()
    return CacheConfig(enabled=enabled, ttl_sec=ttl_sec, max_items=max_items, backend=backend)


# ---------------------------------------------------------------------------
# Abstract backend
# ---------------------------------------------------------------------------

class CacheBackend(abc.ABC):
    """Pluggable cache backend interface."""

    @abc.abstractmethod
    def get(self, key: str) -> Optional[Dict[str, Any]]:
        ...

    @abc.abstractmethod
    def set(self, key: str, value: Dict[str, Any], ttl_sec: float) -> None:
        ...

    @abc.abstractmethod
    def invalidate_by_prefix(self, prefix: str) -> int:
        ...

    @abc.abstractmethod
    def clear(self) -> int:
        ...


# ---------------------------------------------------------------------------
# In-process LRU-TTL backend (original TTLCache, renamed)
# ---------------------------------------------------------------------------

class InProcessBackend(CacheBackend):
    """Thread-safe in-process LRU cache with per-entry TTL."""

    def __init__(self, max_items: int) -> None:
        self._lock = threading.Lock()
        self._store: "OrderedDict[str, Tuple[float, Dict[str, Any]]]" = OrderedDict()
        self._max_items = max_items

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        now = time.time()
        with self._lock:
            item = self._store.get(key)
            if not item:
                return None
            expires_at, value = item
            if expires_at <= now:
                self._store.pop(key, None)
                return None
            self._store.move_to_end(key)
            return value

    def set(self, key: str, value: Dict[str, Any], ttl_sec: float) -> None:
        expires_at = time.time() + max(0.0, ttl_sec)
        with self._lock:
            self._store[key] = (expires_at, value)
            self._store.move_to_end(key)
            while len(self._store) > self._max_items:
                self._store.popitem(last=False)

    def invalidate_by_prefix(self, prefix: str) -> int:
        if not prefix:
            return 0
        with self._lock:
            to_remove: List[str] = [k for k in self._store if prefix in k]
            for k in to_remove:
                self._store.pop(k, None)
            return len(to_remove)

    def clear(self) -> int:
        with self._lock:
            count = len(self._store)
            self._store.clear()
            return count


# Keep TTLCache as an alias for backward compatibility (tests reference it)
TTLCache = InProcessBackend


# ---------------------------------------------------------------------------
# Redis backend
# ---------------------------------------------------------------------------

class RedisBackend(CacheBackend):
    """Redis-backed cache for multi-instance deployments.

    Requires the `redis` package: pip install redis
    """

    def __init__(self, redis_url: Optional[str] = None, key_prefix: Optional[str] = None) -> None:
        self._url = redis_url or os.getenv("KB_REDIS_URL", "redis://127.0.0.1:6379/0")
        self._prefix = key_prefix or os.getenv("KB_REDIS_KEY_PREFIX", "kb:cache:")
        self._client = self._connect()

    def _connect(self):  # type: ignore[no-untyped-def]
        try:
            import redis
            return redis.Redis.from_url(self._url, decode_responses=True)
        except ImportError:
            LOGGER.error("redis package not installed; run: pip install redis")
            raise
        except Exception as exc:
            LOGGER.error("failed to connect to Redis at %s: %s", self._url, exc)
            raise

    def _full_key(self, key: str) -> str:
        return self._prefix + key

    def get(self, key: str) -> Optional[Dict[str, Any]]:
        try:
            raw = self._client.get(self._full_key(key))
            if raw is None:
                return None
            return json.loads(raw)
        except Exception as exc:
            LOGGER.warning("redis GET failed: %s", exc)
            return None

    def set(self, key: str, value: Dict[str, Any], ttl_sec: float) -> None:
        try:
            raw = json.dumps(value, ensure_ascii=False, default=str)
            ttl_ms = max(100, int(ttl_sec * 1000))
            self._client.set(self._full_key(key), raw, px=ttl_ms)
        except Exception as exc:
            LOGGER.warning("redis SET failed: %s", exc)

    def invalidate_by_prefix(self, prefix: str) -> int:
        if not prefix:
            return 0
        try:
            pattern = self._prefix + "*" + prefix.replace("*", "\\*") + "*"
            keys = list(self._client.scan_iter(match=pattern, count=500))
            if keys:
                self._client.delete(*keys)
            return len(keys)
        except Exception as exc:
            LOGGER.warning("redis invalidate failed: %s", exc)
            return 0

    def clear(self) -> int:
        try:
            pattern = self._prefix + "*"
            keys = list(self._client.scan_iter(match=pattern, count=1000))
            if keys:
                self._client.delete(*keys)
            return len(keys)
        except Exception as exc:
            LOGGER.warning("redis clear failed: %s", exc)
            return 0


# ---------------------------------------------------------------------------
# Singleton & public API
# ---------------------------------------------------------------------------

_cache: Optional[CacheBackend] = None


def _get_cache() -> CacheBackend:
    global _cache
    if _cache is None:
        cfg = _load_cache_config()
        if cfg.backend == "redis":
            _cache = RedisBackend()
            LOGGER.info("cache backend: redis")
        else:
            _cache = InProcessBackend(max_items=cfg.max_items)
            LOGGER.info("cache backend: inprocess (max_items=%d)", cfg.max_items)
    return _cache


def make_search_cache_key(payload: Dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _observe_cache(hit: bool) -> None:
    """Emit Prometheus cache metrics (lazy import to avoid circular)."""
    try:
        from ..api.http import KB_CACHE_HITS, KB_CACHE_MISSES
        if hit:
            KB_CACHE_HITS.inc()
        else:
            KB_CACHE_MISSES.inc()
    except Exception:  # noqa: BLE001
        pass


def cached_search_get(key: str) -> Optional[Dict[str, Any]]:
    cfg = _load_cache_config()
    if not cfg.enabled or cfg.ttl_sec <= 0:
        return None
    result = _get_cache().get(key)
    _observe_cache(result is not None)
    return result


def cached_search_set(key: str, value: Dict[str, Any]) -> None:
    cfg = _load_cache_config()
    if not cfg.enabled or cfg.ttl_sec <= 0:
        return
    _get_cache().set(key, value, cfg.ttl_sec)


def invalidate_cache_for_dataset(tenant_id: str, dataset_id: str) -> int:
    """Invalidate cached search results for a specific tenant+dataset after ingest."""
    prefix = f'"tenant_id":"{tenant_id}"'
    count = _get_cache().invalidate_by_prefix(prefix)
    if dataset_id:
        count2 = _get_cache().invalidate_by_prefix(f'"dataset_ids"')
        count = max(count, count2)
    if count > 0:
        LOGGER.info("cache invalidated: tenant=%s dataset=%s evicted=%d", tenant_id, dataset_id, count)
    return count
