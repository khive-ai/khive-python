from __future__ import annotations

import json
from typing import Any

import httpx
import pytest

from khive._core.client import Khive, AsyncKhive


class MockTransport(httpx.BaseTransport):
    """Mock HTTP transport that records requests and returns predefined responses."""

    def __init__(self) -> None:
        self.requests: list[httpx.Request] = []
        self._routes: dict[str, tuple[int, Any, dict[str, str]]] = {}
        self._sequence: list[httpx.Response] = []

    def add_response(
        self,
        service_action: str,
        *,
        result: Any = None,
        status: int = 200,
        headers: dict[str, str] | None = None,
    ) -> None:
        if status >= 400:
            body: Any = {"error": {"message": result or "Error"}}
        else:
            body = {"result": result if result is not None else {}}
        self._routes[service_action] = (status, body, headers or {})

    def set_sequence(self, responses: list[httpx.Response]) -> None:
        self._sequence = list(responses)

    def handle_request(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)

        if self._sequence:
            return self._sequence.pop(0)

        url = str(request.url)
        for pattern, (status, body, hdrs) in self._routes.items():
            if url.endswith(pattern):
                return httpx.Response(status, json=body, headers=hdrs)

        return httpx.Response(200, json={"result": {}})

    @property
    def last_request(self) -> httpx.Request:
        assert self.requests, "No requests recorded"
        return self.requests[-1]

    @property
    def last_body(self) -> dict[str, Any]:
        return json.loads(self.last_request.content)

    @property
    def request_count(self) -> int:
        return len(self.requests)


class AsyncMockTransport(httpx.AsyncBaseTransport):
    def __init__(self, sync: MockTransport) -> None:
        self._sync = sync

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        return self._sync.handle_request(request)


@pytest.fixture
def transport() -> MockTransport:
    return MockTransport()


@pytest.fixture
def sync_client(transport: MockTransport) -> Khive:
    client = Khive(api_key="kh_test_123", base_url="https://test.khive.dev")
    client._client = httpx.Client(transport=transport)
    return client


@pytest.fixture
def async_client(transport: MockTransport) -> AsyncKhive:
    client = AsyncKhive(api_key="kh_test_123", base_url="https://test.khive.dev")
    client._client = httpx.AsyncClient(transport=AsyncMockTransport(transport))
    return client
