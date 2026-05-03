from __future__ import annotations

import httpx
import pytest

from khive._core.errors import (
    KhiveError,
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
    BadRequestError,
    AuthenticationError,
    PermissionDeniedError,
    NotFoundError,
    ConflictError,
    UnprocessableEntityError,
    RateLimitError,
    InternalServerError,
)
from khive._core.base_client import _BaseClient


class TestErrorHierarchy:
    def test_khive_error_is_exception(self):
        assert issubclass(KhiveError, Exception)

    def test_connection_errors(self):
        assert issubclass(APIConnectionError, KhiveError)
        assert issubclass(APITimeoutError, APIConnectionError)

    def test_status_error_hierarchy(self):
        assert issubclass(APIStatusError, KhiveError)
        for cls in (
            BadRequestError,
            AuthenticationError,
            PermissionDeniedError,
            NotFoundError,
            ConflictError,
            UnprocessableEntityError,
            RateLimitError,
            InternalServerError,
        ):
            assert issubclass(cls, APIStatusError)

    def test_khive_error_message(self):
        err = KhiveError("something broke")
        assert err.message == "something broke"
        assert str(err) == "something broke"


class TestStatusCodeMapping:
    @pytest.fixture
    def base_client(self):
        return _BaseClient(api_key="test")

    @pytest.mark.parametrize(
        "status,expected_cls",
        [
            (400, BadRequestError),
            (401, AuthenticationError),
            (403, PermissionDeniedError),
            (404, NotFoundError),
            (409, ConflictError),
            (422, UnprocessableEntityError),
            (429, RateLimitError),
            (500, InternalServerError),
            (502, InternalServerError),
            (503, InternalServerError),
        ],
    )
    def test_make_status_error(self, base_client, status, expected_cls):
        resp = httpx.Response(status, json={})
        err = base_client._make_status_error(resp, f"Error {status}")
        assert isinstance(err, expected_cls)
        assert err.status_code == status

    def test_unknown_status_code_fallback(self, base_client):
        resp = httpx.Response(418, json={})
        err = base_client._make_status_error(resp, "I'm a teapot")
        assert type(err) is APIStatusError
        assert err.status_code == 418


class TestErrorAttributes:
    def _make_error(self, cls, status, message="test error", headers=None):
        resp = httpx.Response(status, json={}, headers=headers or {})
        return cls(message=message, status_code=status, response=resp)

    def test_status_code(self):
        err = self._make_error(AuthenticationError, 401)
        assert err.status_code == 401

    def test_response_object(self):
        resp = httpx.Response(404, json={})
        err = NotFoundError(message="not found", status_code=404, response=resp)
        assert err.response is resp

    def test_message(self):
        err = self._make_error(BadRequestError, 400, "bad request")
        assert err.message == "bad request"

    def test_repr_format(self):
        err = self._make_error(AuthenticationError, 401, "unauthorized")
        r = repr(err)
        assert "AuthenticationError" in r
        assert "401" in r
        assert "unauthorized" in r

    def test_request_id_present(self):
        err = self._make_error(InternalServerError, 500, headers={"x-request-id": "req-abc123"})
        assert err.request_id == "req-abc123"

    def test_request_id_missing(self):
        err = self._make_error(InternalServerError, 500)
        assert err.request_id is None


class TestRateLimitRetryAfter:
    def test_retry_after_present(self):
        resp = httpx.Response(429, json={}, headers={"Retry-After": "30"})
        err = RateLimitError(message="rate limited", status_code=429, response=resp)
        assert err.retry_after == 30.0

    def test_retry_after_float(self):
        resp = httpx.Response(429, json={}, headers={"Retry-After": "1.5"})
        err = RateLimitError(message="rate limited", status_code=429, response=resp)
        assert err.retry_after == 1.5

    def test_retry_after_missing(self):
        resp = httpx.Response(429, json={})
        err = RateLimitError(message="rate limited", status_code=429, response=resp)
        assert err.retry_after is None

    def test_retry_after_invalid(self):
        resp = httpx.Response(429, json={}, headers={"Retry-After": "not-a-number"})
        err = RateLimitError(message="rate limited", status_code=429, response=resp)
        assert err.retry_after is None


class TestConnectionErrors:
    def test_connection_error_message(self):
        err = APIConnectionError("connection refused")
        assert err.message == "connection refused"

    def test_timeout_error_message(self):
        err = APITimeoutError("request timed out")
        assert err.message == "request timed out"
        assert isinstance(err, APIConnectionError)
