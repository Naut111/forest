"""Tests for core.error_codes structured error hierarchy."""

from __future__ import annotations

import pytest

from app.core.error_codes import (
    KBACLError,
    KBBackpressureError,
    KBError,
    KBErrorBase,
    KBMissingParamsError,
    KBUpstreamError,
    KBUpstreamTimeout,
    KBValidationError,
)


class TestKBErrorBase:
    def test_base_defaults(self):
        err = KBErrorBase("test msg")
        assert err.code == 0
        assert err.kind == ""
        assert err.retriable is False
        assert err.retry_after_ms == 0
        assert err.message == "test msg"
        assert str(err) == "test msg"

    def test_to_response(self):
        err = KBErrorBase("hello")
        resp = err.to_response()
        assert resp == {
            "code": 0,
            "message": "hello",
            "retriable": False,
            "retry_after_ms": 0,
            "kind": "",
        }

    def test_is_exception(self):
        with pytest.raises(KBErrorBase):
            raise KBErrorBase("boom")


class TestKBValidationError:
    def test_attrs(self):
        err = KBValidationError("bad param")
        assert err.code == 1001
        assert err.kind == "invalid_params"
        assert err.retriable is False
        resp = err.to_response()
        assert resp["code"] == 1001
        assert resp["kind"] == "invalid_params"

    def test_inherits_base(self):
        assert issubclass(KBValidationError, KBErrorBase)
        assert issubclass(KBValidationError, Exception)


class TestKBACLError:
    def test_attrs(self):
        err = KBACLError("forbidden")
        assert err.code == 2001
        assert err.kind == "acl_denied"
        assert err.retriable is False


class TestKBUpstreamError:
    def test_retriable(self):
        err = KBUpstreamError("ragflow down")
        assert err.code == 3001
        assert err.kind == "upstream"
        assert err.retriable is True


class TestKBUpstreamTimeout:
    def test_retry_after(self):
        err = KBUpstreamTimeout("timeout")
        assert err.code == 3002
        assert err.retriable is True
        assert err.retry_after_ms == 2000


class TestKBBackpressureError:
    def test_retry_after(self):
        err = KBBackpressureError("too busy")
        assert err.code == 4001
        assert err.retriable is True
        assert err.retry_after_ms == 500


class TestKBMissingParamsError:
    def test_attrs(self):
        err = KBMissingParamsError("missing query")
        assert err.code == 1002
        assert err.kind == "missing_params"


class TestKBErrorAlias:
    def test_alias(self):
        assert KBError is KBErrorBase


class TestInheritance:
    @pytest.mark.parametrize("cls", [
        KBValidationError,
        KBMissingParamsError,
        KBACLError,
        KBUpstreamError,
        KBUpstreamTimeout,
        KBBackpressureError,
    ])
    def test_all_inherit_base(self, cls):
        assert issubclass(cls, KBErrorBase)

    @pytest.mark.parametrize("cls", [
        KBValidationError,
        KBMissingParamsError,
        KBACLError,
        KBUpstreamError,
        KBUpstreamTimeout,
        KBBackpressureError,
    ])
    def test_all_are_exceptions(self, cls):
        with pytest.raises(cls):
            raise cls("test")
