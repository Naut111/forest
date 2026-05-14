"""Tests for per-tenant rate limiter."""

from __future__ import annotations

import time

from app.core.rate_limiter import TenantRateLimiter, TokenBucket


class TestTokenBucket:
    def test_acquire_within_burst(self):
        bucket = TokenBucket(rate=10, burst=5)
        for _ in range(5):
            assert bucket.try_acquire()
        assert not bucket.try_acquire()

    def test_refill_after_time(self):
        bucket = TokenBucket(rate=100, burst=5)
        for _ in range(5):
            bucket.try_acquire()
        assert not bucket.try_acquire()
        time.sleep(0.06)
        assert bucket.try_acquire()

    def test_available_reflects_tokens(self):
        bucket = TokenBucket(rate=10, burst=3)
        assert bucket.available >= 2.9
        bucket.try_acquire()
        assert bucket.available >= 1.9


class TestTenantRateLimiter:
    def test_disabled_always_allows(self):
        limiter = TenantRateLimiter(enabled=False)
        for _ in range(1000):
            assert limiter.allow("t1")

    def test_tenant_isolation(self):
        limiter = TenantRateLimiter(tenant_rate=100, tenant_burst=3, global_rate=1000, global_burst=500, enabled=True)
        for _ in range(3):
            assert limiter.allow("tenant_a")
        assert not limiter.allow("tenant_a")
        assert limiter.allow("tenant_b")

    def test_global_limit(self):
        limiter = TenantRateLimiter(tenant_rate=1000, tenant_burst=1000, global_rate=100, global_burst=5, enabled=True)
        for _ in range(5):
            assert limiter.allow(f"t{_}")
        assert not limiter.allow("t_extra")

    def test_max_tenants_eviction(self):
        limiter = TenantRateLimiter(
            tenant_rate=100, tenant_burst=10, global_rate=10000, global_burst=10000, enabled=True,
        )
        limiter._max_tenants = 3
        for i in range(5):
            limiter.allow(f"tenant_{i}")
        assert len(limiter._tenant_buckets) <= 3
