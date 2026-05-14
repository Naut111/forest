"""Tests for core.resilience — retry_call and CircuitBreaker."""

from __future__ import annotations

import time

import pytest
import requests

from app.core.resilience import CircuitBreaker, retry_call


class TestRetryCall:
    def test_success_no_retry(self):
        call_count = 0

        def fn():
            nonlocal call_count
            call_count += 1
            return "ok"

        result = retry_call(fn, max_retries=2)
        assert result == "ok"
        assert call_count == 1

    def test_retries_on_timeout(self):
        call_count = 0

        def fn():
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise requests.Timeout("timeout")
            return "recovered"

        result = retry_call(fn, max_retries=3, base_delay=0.01)
        assert result == "recovered"
        assert call_count == 3

    def test_retries_on_connection_error(self):
        call_count = 0

        def fn():
            nonlocal call_count
            call_count += 1
            if call_count < 2:
                raise requests.ConnectionError("conn refused")
            return "ok"

        result = retry_call(fn, max_retries=2, base_delay=0.01)
        assert result == "ok"
        assert call_count == 2

    def test_no_retry_on_value_error(self):
        call_count = 0

        def fn():
            nonlocal call_count
            call_count += 1
            raise ValueError("bad input")

        with pytest.raises(ValueError, match="bad input"):
            retry_call(fn, max_retries=3, base_delay=0.01)
        assert call_count == 1

    def test_exhausted_retries(self):
        call_count = 0

        def fn():
            nonlocal call_count
            call_count += 1
            raise requests.Timeout("always timeout")

        with pytest.raises(requests.Timeout):
            retry_call(fn, max_retries=2, base_delay=0.01)
        assert call_count == 3  # 1 initial + 2 retries


class TestCircuitBreaker:
    def test_starts_closed(self):
        cb = CircuitBreaker(name="test", failure_threshold=3, recovery_timeout_sec=1)
        assert cb.state == CircuitBreaker.CLOSED
        assert not cb.is_open

    def test_opens_after_threshold(self):
        cb = CircuitBreaker(name="test", failure_threshold=3, recovery_timeout_sec=60)
        cb.record_failure()
        cb.record_failure()
        assert cb.state == CircuitBreaker.CLOSED
        cb.record_failure()
        assert cb.state == CircuitBreaker.OPEN
        assert cb.is_open

    def test_success_resets_failure_count(self):
        cb = CircuitBreaker(name="test", failure_threshold=3, recovery_timeout_sec=60)
        cb.record_failure()
        cb.record_failure()
        cb.record_success()
        cb.record_failure()
        cb.record_failure()
        assert cb.state == CircuitBreaker.CLOSED

    def test_half_open_after_recovery_timeout(self):
        cb = CircuitBreaker(name="test", failure_threshold=2, recovery_timeout_sec=0.05)
        cb.record_failure()
        cb.record_failure()
        assert cb.state == CircuitBreaker.OPEN
        time.sleep(0.08)
        assert cb.state == CircuitBreaker.HALF_OPEN

    def test_half_open_to_closed_on_success(self):
        cb = CircuitBreaker(name="test", failure_threshold=2, recovery_timeout_sec=0.05)
        cb.record_failure()
        cb.record_failure()
        time.sleep(0.08)
        assert cb.state == CircuitBreaker.HALF_OPEN
        cb.record_success()
        cb.record_success()
        assert cb.state == CircuitBreaker.CLOSED

    def test_half_open_to_open_on_failure(self):
        cb = CircuitBreaker(name="test", failure_threshold=2, recovery_timeout_sec=0.05)
        cb.record_failure()
        cb.record_failure()
        time.sleep(0.08)
        assert cb.state == CircuitBreaker.HALF_OPEN
        cb.record_failure()
        assert cb.state == CircuitBreaker.OPEN
