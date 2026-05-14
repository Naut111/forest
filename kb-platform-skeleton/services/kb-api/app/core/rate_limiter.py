from __future__ import annotations

"""Per-tenant token-bucket rate limiter.

Prevents a single tenant from exhausting global capacity. Each tenant gets
an independent bucket with configurable rate (requests/sec) and burst size.

Environment variables:
- KB_RATE_LIMIT_ENABLED: true/false (default: true)
- KB_RATE_LIMIT_RATE: tokens refilled per second per tenant (default: 20)
- KB_RATE_LIMIT_BURST: max burst size per tenant (default: 50)
- KB_RATE_LIMIT_GLOBAL_RATE: global rate across all tenants (default: 200)
- KB_RATE_LIMIT_GLOBAL_BURST: global burst size (default: 500)
"""

import logging
import os
import threading
import time
from typing import Dict, Optional

LOGGER = logging.getLogger("kb.rate_limiter")


class TokenBucket:
    """Thread-safe token bucket."""

    __slots__ = ("_rate", "_burst", "_tokens", "_last_refill", "_lock")

    def __init__(self, rate: float, burst: int) -> None:
        self._rate = max(0.1, rate)
        self._burst = max(1, burst)
        self._tokens = float(burst)
        self._last_refill = time.monotonic()
        self._lock = threading.Lock()

    def try_acquire(self) -> bool:
        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_refill
            self._tokens = min(self._burst, self._tokens + elapsed * self._rate)
            self._last_refill = now
            if self._tokens >= 1.0:
                self._tokens -= 1.0
                return True
            return False

    @property
    def available(self) -> float:
        with self._lock:
            now = time.monotonic()
            elapsed = now - self._last_refill
            return min(self._burst, self._tokens + elapsed * self._rate)


class TenantRateLimiter:
    """Per-tenant + global rate limiting using token buckets."""

    def __init__(
        self,
        tenant_rate: Optional[float] = None,
        tenant_burst: Optional[int] = None,
        global_rate: Optional[float] = None,
        global_burst: Optional[int] = None,
        enabled: Optional[bool] = None,
    ) -> None:
        if enabled is None:
            enabled = (os.getenv("KB_RATE_LIMIT_ENABLED", "true") or "true").strip().lower() in {
                "1", "true", "yes", "on",
            }
        self.enabled = enabled
        self._tenant_rate = tenant_rate or float(os.getenv("KB_RATE_LIMIT_RATE", "20") or "20")
        self._tenant_burst = tenant_burst or int(os.getenv("KB_RATE_LIMIT_BURST", "50") or "50")
        self._global_rate = global_rate or float(os.getenv("KB_RATE_LIMIT_GLOBAL_RATE", "200") or "200")
        self._global_burst = global_burst or int(os.getenv("KB_RATE_LIMIT_GLOBAL_BURST", "500") or "500")

        self._global_bucket = TokenBucket(self._global_rate, self._global_burst)
        self._tenant_buckets: Dict[str, TokenBucket] = {}
        self._lock = threading.Lock()
        self._max_tenants = int(os.getenv("KB_RATE_LIMIT_MAX_TENANTS", "1000") or "1000")

    def _get_tenant_bucket(self, tenant_id: str) -> TokenBucket:
        bucket = self._tenant_buckets.get(tenant_id)
        if bucket is not None:
            return bucket
        with self._lock:
            bucket = self._tenant_buckets.get(tenant_id)
            if bucket is not None:
                return bucket
            if len(self._tenant_buckets) >= self._max_tenants:
                oldest_key = next(iter(self._tenant_buckets))
                del self._tenant_buckets[oldest_key]
            bucket = TokenBucket(self._tenant_rate, self._tenant_burst)
            self._tenant_buckets[tenant_id] = bucket
            return bucket

    def allow(self, tenant_id: str) -> bool:
        """Return True if the request is allowed, False if rate-limited."""
        if not self.enabled:
            return True

        if not self._global_bucket.try_acquire():
            LOGGER.warning("global rate limit exceeded")
            return False

        bucket = self._get_tenant_bucket(tenant_id)
        if not bucket.try_acquire():
            LOGGER.warning("tenant rate limit exceeded: tenant=%s", tenant_id)
            return False

        return True


_limiter: Optional[TenantRateLimiter] = None


def get_rate_limiter() -> TenantRateLimiter:
    global _limiter
    if _limiter is None:
        _limiter = TenantRateLimiter()
    return _limiter
