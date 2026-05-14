from __future__ import annotations

"""Retry and circuit breaker utilities for upstream calls.

Provides:
- retry_call: exponential backoff retry for transient failures
- CircuitBreaker: half-open/open/closed state machine to avoid cascading failures
"""

import logging
import os
import threading
import time
from typing import Any, Callable, Optional, Set, Tuple, TypeVar

import requests

LOGGER = logging.getLogger("kb.resilience")

T = TypeVar("T")

RETRYABLE_EXCEPTIONS: Tuple[type, ...] = (
    requests.Timeout,
    requests.ConnectionError,
)

RETRYABLE_STATUS_CODES: Set[int] = {502, 503, 504, 429}


def _is_retryable(exc: Exception) -> bool:
    if isinstance(exc, RETRYABLE_EXCEPTIONS):
        return True
    if isinstance(exc, requests.HTTPError) and exc.response is not None:
        return exc.response.status_code in RETRYABLE_STATUS_CODES
    return False


def retry_call(
    fn: Callable[..., T],
    *args: Any,
    max_retries: Optional[int] = None,
    base_delay: Optional[float] = None,
    max_delay: Optional[float] = None,
    **kwargs: Any,
) -> T:
    """Call fn with exponential backoff retry on transient failures.

    Only retries on timeout, connection error, and 502/503/504/429 status codes.
    Non-retryable errors (400, 401, 403, etc.) are raised immediately.
    """
    if max_retries is None:
        max_retries = int(os.getenv("KB_SEARCH_MAX_RETRIES", "2") or "2")
    if base_delay is None:
        base_delay = float(os.getenv("KB_SEARCH_RETRY_BASE_DELAY", "0.3") or "0.3")
    if max_delay is None:
        max_delay = float(os.getenv("KB_SEARCH_RETRY_MAX_DELAY", "3.0") or "3.0")

    last_exc: Optional[Exception] = None
    for attempt in range(max_retries + 1):
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            last_exc = exc
            if attempt >= max_retries or not _is_retryable(exc):
                raise
            delay = min(max_delay, base_delay * (2 ** attempt))
            LOGGER.warning(
                "retryable upstream error (attempt %d/%d, delay=%.2fs): %s",
                attempt + 1, max_retries + 1, delay, exc,
            )
            time.sleep(delay)

    raise last_exc  # type: ignore[misc]


class CircuitBreaker:
    """Simple circuit breaker: tracks consecutive failures and opens the circuit.

    States:
    - CLOSED: normal operation, requests pass through
    - OPEN: failures exceeded threshold, requests fail fast
    - HALF_OPEN: after recovery_timeout, allow one probe request
    """

    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"

    def __init__(
        self,
        name: str = "upstream",
        failure_threshold: Optional[int] = None,
        recovery_timeout_sec: Optional[float] = None,
    ) -> None:
        self.name = name
        self.failure_threshold = failure_threshold or int(
            os.getenv("KB_CIRCUIT_FAILURE_THRESHOLD", "5") or "5"
        )
        self.recovery_timeout_sec = recovery_timeout_sec or float(
            os.getenv("KB_CIRCUIT_RECOVERY_TIMEOUT_SEC", "30") or "30"
        )
        self._lock = threading.Lock()
        self._state = self.CLOSED
        self._failure_count = 0
        self._last_failure_time: float = 0
        self._consecutive_successes = 0

    @property
    def state(self) -> str:
        with self._lock:
            if self._state == self.OPEN:
                if time.time() - self._last_failure_time >= self.recovery_timeout_sec:
                    self._state = self.HALF_OPEN
                    self._consecutive_successes = 0
            return self._state

    def record_success(self) -> None:
        with self._lock:
            if self._state == self.HALF_OPEN:
                self._consecutive_successes += 1
                if self._consecutive_successes >= 2:
                    self._state = self.CLOSED
                    self._failure_count = 0
                    LOGGER.info("circuit breaker [%s] closed after recovery", self.name)
            else:
                self._failure_count = 0

    def record_failure(self) -> None:
        with self._lock:
            self._failure_count += 1
            self._last_failure_time = time.time()
            if self._state == self.HALF_OPEN:
                self._state = self.OPEN
                LOGGER.warning("circuit breaker [%s] re-opened from half-open", self.name)
            elif self._failure_count >= self.failure_threshold:
                self._state = self.OPEN
                LOGGER.warning(
                    "circuit breaker [%s] opened: %d consecutive failures",
                    self.name, self._failure_count,
                )

    @property
    def is_open(self) -> bool:
        return self.state == self.OPEN


_breakers: dict[str, CircuitBreaker] = {}
_breakers_lock = threading.Lock()


def get_circuit_breaker(name: str = "ragflow") -> CircuitBreaker:
    """Return the named circuit breaker singleton."""
    if name in _breakers:
        return _breakers[name]
    with _breakers_lock:
        if name not in _breakers:
            _breakers[name] = CircuitBreaker(name=name)
        return _breakers[name]
