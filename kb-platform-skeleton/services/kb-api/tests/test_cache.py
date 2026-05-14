"""Tests for core.cache — TTLCache and public helpers."""

from __future__ import annotations

import os
import time

import pytest

from app.core.cache import TTLCache, make_search_cache_key


class TestTTLCache:
    def test_get_set(self):
        c = TTLCache(max_items=10)
        c.set("k1", {"a": 1}, ttl_sec=10)
        assert c.get("k1") == {"a": 1}

    def test_miss(self):
        c = TTLCache(max_items=10)
        assert c.get("nonexistent") is None

    def test_expiry(self):
        c = TTLCache(max_items=10)
        c.set("k1", {"a": 1}, ttl_sec=0.05)
        time.sleep(0.08)
        assert c.get("k1") is None

    def test_max_items_eviction(self):
        c = TTLCache(max_items=3)
        c.set("a", {"v": "a"}, ttl_sec=10)
        c.set("b", {"v": "b"}, ttl_sec=10)
        c.set("c", {"v": "c"}, ttl_sec=10)
        c.set("d", {"v": "d"}, ttl_sec=10)
        assert c.get("a") is None  # evicted (oldest)
        assert c.get("b") == {"v": "b"}
        assert c.get("d") == {"v": "d"}

    def test_clear(self):
        c = TTLCache(max_items=10)
        c.set("x", {"v": 1}, ttl_sec=10)
        c.set("y", {"v": 2}, ttl_sec=10)
        count = c.clear()
        assert count == 2
        assert c.get("x") is None

    def test_invalidate_by_prefix(self):
        c = TTLCache(max_items=100)
        c.set('{"tenant_id":"t1","q":"hello"}', {"v": 1}, ttl_sec=10)
        c.set('{"tenant_id":"t1","q":"world"}', {"v": 2}, ttl_sec=10)
        c.set('{"tenant_id":"t2","q":"hello"}', {"v": 3}, ttl_sec=10)
        removed = c.invalidate_by_prefix('"tenant_id":"t1"')
        assert removed == 2
        assert c.get('{"tenant_id":"t2","q":"hello"}') == {"v": 3}

    def test_invalidate_by_prefix_empty(self):
        c = TTLCache(max_items=10)
        assert c.invalidate_by_prefix("") == 0

    def test_move_to_end_on_access(self):
        c = TTLCache(max_items=3)
        c.set("a", {"v": "a"}, ttl_sec=10)
        c.set("b", {"v": "b"}, ttl_sec=10)
        c.set("c", {"v": "c"}, ttl_sec=10)
        c.get("a")  # touch a → moves to end
        c.set("d", {"v": "d"}, ttl_sec=10)
        assert c.get("a") == {"v": "a"}  # a should survive
        assert c.get("b") is None  # b was evicted (oldest untouched)


class TestMakeSearchCacheKey:
    def test_deterministic(self):
        payload = {"query": "hello", "dataset_ids": ["d1"], "topk": 5}
        k1 = make_search_cache_key(payload)
        k2 = make_search_cache_key(payload)
        assert k1 == k2

    def test_sorted_keys(self):
        k1 = make_search_cache_key({"b": 2, "a": 1})
        k2 = make_search_cache_key({"a": 1, "b": 2})
        assert k1 == k2

    def test_unicode(self):
        key = make_search_cache_key({"q": "中文查询"})
        assert "中文查询" in key
