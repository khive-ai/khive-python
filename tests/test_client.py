from __future__ import annotations

from unittest.mock import patch

import httpx
import pytest

from khive._core.client import Khive, AsyncKhive
from khive._core.constants import DEFAULT_BASE_URL, API_KEY_HEADER
from khive._core.errors import (
    AuthenticationError,
    PermissionDeniedError,
    NotFoundError,
    InternalServerError,
)

from conftest import AsyncMockTransport


class TestClientConstruction:
    def test_api_key_explicit(self):
        client = Khive(api_key="kh_explicit_key")
        assert client.api_key == "kh_explicit_key"
        client.close()

    def test_api_key_from_env(self, monkeypatch):
        monkeypatch.setenv("KHIVE_API_KEY", "kh_env_key")
        client = Khive()
        assert client.api_key == "kh_env_key"
        client.close()

    def test_missing_api_key(self, monkeypatch):
        monkeypatch.delenv("KHIVE_API_KEY", raising=False)
        monkeypatch.delenv("KHIVE_BASE_URL", raising=False)
        client = Khive()
        assert client.api_key is None
        client.close()

    def test_custom_base_url(self):
        client = Khive(api_key="test", base_url="https://custom.example.com")
        assert client.base_url == "https://custom.example.com"
        assert client._build_url("memory", "recall") == (
            "https://custom.example.com/v1/ops/memory.recall"
        )
        client.close()

    def test_default_base_url(self, monkeypatch):
        monkeypatch.delenv("KHIVE_BASE_URL", raising=False)
        client = Khive(api_key="test")
        assert client.base_url == DEFAULT_BASE_URL
        client.close()

    def test_base_url_from_env(self, monkeypatch):
        monkeypatch.setenv("KHIVE_BASE_URL", "https://env.example.com")
        client = Khive(api_key="test")
        assert client.base_url == "https://env.example.com"
        client.close()

    def test_headers_include_api_key(self):
        client = Khive(api_key="kh_my_key")
        headers = client._build_headers()
        assert headers[API_KEY_HEADER] == "kh_my_key"
        assert headers["Content-Type"] == "application/json"
        assert "khive-python/" in headers["User-Agent"]
        client.close()

    def test_headers_without_api_key(self, monkeypatch):
        monkeypatch.delenv("KHIVE_API_KEY", raising=False)
        client = Khive()
        headers = client._build_headers()
        assert API_KEY_HEADER not in headers
        client.close()

    def test_custom_headers(self):
        client = Khive(api_key="test", default_headers={"X-Custom": "value"})
        headers = client._build_headers()
        assert headers["X-Custom"] == "value"
        client.close()

    def test_timeout_and_retries(self):
        client = Khive(api_key="test", timeout=30.0, max_retries=5)
        assert client.timeout == 30.0
        assert client.max_retries == 5
        client.close()


class TestContextManager:
    def test_sync_context_manager(self, transport):
        transport.add_response("memory.recall", result={"items": []})
        with Khive(api_key="test") as client:
            client._client = httpx.Client(transport=transport)
            result = client.memory.recall(query="test")
            assert result.items == []

    async def test_async_context_manager(self, transport):
        transport.add_response("memory.recall", result={"items": []})
        async with AsyncKhive(api_key="test") as client:
            client._client = httpx.AsyncClient(transport=AsyncMockTransport(transport))
            result = await client.memory.recall(query="test")
            assert result.items == []


class TestResponseHandling:
    def test_unwraps_result_envelope(self, sync_client, transport):
        transport.add_response("memory.stats", result={"total": 42})
        result = sync_client.memory.stats()
        assert result.total == 42

    def test_handles_raw_response(self, transport):
        transport.set_sequence(
            [
                httpx.Response(200, json={"items": [], "total": 0}),
            ]
        )
        client = Khive(api_key="test", max_retries=0)
        client._client = httpx.Client(transport=transport)
        raw = client._request("test", "action", body={})
        assert raw == {"items": [], "total": 0}
        client.close()


class TestRetry:
    def test_retry_on_429_with_retry_after(self, transport):
        with patch("khive._core.base_client.time.sleep") as mock_sleep:
            transport.set_sequence(
                [
                    httpx.Response(
                        429,
                        json={"error": {"message": "rate limited"}},
                        headers={"Retry-After": "2"},
                    ),
                    httpx.Response(200, json={"result": {"total": 10}}),
                ]
            )
            client = Khive(api_key="test", max_retries=2)
            client._client = httpx.Client(transport=transport)
            result = client._request("memory", "stats", body={})
            assert result == {"total": 10}
            assert transport.request_count == 2
            mock_sleep.assert_called_once()
            assert mock_sleep.call_args[0][0] == 2.0
            client.close()

    def test_retry_on_500_with_backoff(self, transport):
        with patch("khive._core.base_client.time.sleep") as mock_sleep:
            transport.set_sequence(
                [
                    httpx.Response(500, json={"error": {"message": "internal"}}),
                    httpx.Response(200, json={"result": {}}),
                ]
            )
            client = Khive(api_key="test", max_retries=2)
            client._client = httpx.Client(transport=transport)
            client._request("memory", "stats", body={})
            assert transport.request_count == 2
            mock_sleep.assert_called_once()
            delay = mock_sleep.call_args[0][0]
            assert 0 < delay <= 30.0
            client.close()

    def test_no_retry_on_401(self, transport):
        with patch("khive._core.base_client.time.sleep") as mock_sleep:
            transport.set_sequence(
                [
                    httpx.Response(401, json={"error": {"message": "unauthorized"}}),
                ]
            )
            client = Khive(api_key="test", max_retries=2)
            client._client = httpx.Client(transport=transport)
            with pytest.raises(AuthenticationError):
                client._request("memory", "recall", body={})
            assert transport.request_count == 1
            mock_sleep.assert_not_called()
            client.close()

    def test_no_retry_on_403(self, transport):
        with patch("khive._core.base_client.time.sleep") as mock_sleep:
            transport.set_sequence(
                [
                    httpx.Response(403, json={"error": {"message": "forbidden"}}),
                ]
            )
            client = Khive(api_key="test", max_retries=2)
            client._client = httpx.Client(transport=transport)
            with pytest.raises(PermissionDeniedError):
                client._request("memory", "recall", body={})
            assert transport.request_count == 1
            mock_sleep.assert_not_called()
            client.close()

    def test_no_retry_on_404(self, transport):
        with patch("khive._core.base_client.time.sleep") as mock_sleep:
            transport.set_sequence(
                [
                    httpx.Response(404, json={"error": {"message": "not found"}}),
                ]
            )
            client = Khive(api_key="test", max_retries=2)
            client._client = httpx.Client(transport=transport)
            with pytest.raises(NotFoundError):
                client._request("memory", "recall", body={})
            assert transport.request_count == 1
            mock_sleep.assert_not_called()
            client.close()

    def test_max_retries_exhausted(self, transport):
        with patch("khive._core.base_client.time.sleep"):
            transport.set_sequence(
                [
                    httpx.Response(500, json={"error": {"message": "fail"}}),
                    httpx.Response(500, json={"error": {"message": "fail"}}),
                    httpx.Response(500, json={"error": {"message": "fail"}}),
                ]
            )
            client = Khive(api_key="test", max_retries=2)
            client._client = httpx.Client(transport=transport)
            with pytest.raises(InternalServerError):
                client._request("memory", "recall", body={})
            assert transport.request_count == 3
            client.close()


class TestServiceNamespaces:
    def test_all_namespaces_accessible(self, sync_client):
        assert sync_client.memory is not None
        assert sync_client.communication is not None
        assert sync_client.work is not None
        assert sync_client.graph is not None
        assert sync_client.tools is not None

    def test_namespace_cached(self, sync_client):
        mem1 = sync_client.memory
        mem2 = sync_client.memory
        assert mem1 is mem2
