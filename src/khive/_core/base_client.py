from __future__ import annotations

import os
import time
import random
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel

from khive._core.constants import (
    DEFAULT_BASE_URL,
    DEFAULT_TIMEOUT,
    DEFAULT_MAX_RETRIES,
    API_KEY_ENV_VAR,
    BASE_URL_ENV_VAR,
    API_KEY_HEADER,
)
from khive._core.errors import (
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
    AuthenticationError,
    PermissionDeniedError,
    NotFoundError,
    RateLimitError,
    UnprocessableEntityError,
    InternalServerError,
    BadRequestError,
    ConflictError,
)

T = TypeVar("T", bound=BaseModel)

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class _BaseClient:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        base_url: str | None = None,
        namespace: str | None = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        default_headers: dict[str, str] | None = None,
    ) -> None:
        self.api_key = api_key or os.environ.get(API_KEY_ENV_VAR)
        self.base_url = base_url or os.environ.get(BASE_URL_ENV_VAR) or DEFAULT_BASE_URL
        self.namespace = namespace or os.environ.get("KHIVE_NAMESPACE", "default")
        self.timeout = timeout
        self.max_retries = max_retries
        self._custom_headers = default_headers or {}

    def _build_headers(self) -> dict[str, str]:
        headers: dict[str, str] = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": f"khive-python/{self._version}",
        }
        if self.api_key:
            headers[API_KEY_HEADER] = self.api_key
        if self.namespace:
            headers["X-Khive-Namespace"] = self.namespace
        headers.update(self._custom_headers)
        return headers

    @property
    def _version(self) -> str:
        from khive._version import __version__

        return __version__

    def _build_url(self, service: str, action: str) -> str:
        return f"{self.base_url}/v1/ops/{service}.{action}"

    def _make_status_error(self, response: httpx.Response, message: str) -> APIStatusError:
        error_cls: type[APIStatusError]
        match response.status_code:
            case 400:
                error_cls = BadRequestError
            case 401:
                error_cls = AuthenticationError
            case 403:
                error_cls = PermissionDeniedError
            case 404:
                error_cls = NotFoundError
            case 409:
                error_cls = ConflictError
            case 422:
                error_cls = UnprocessableEntityError
            case 429:
                error_cls = RateLimitError
            case code if code >= 500:
                error_cls = InternalServerError
            case _:
                error_cls = APIStatusError
        return error_cls(
            message=message,
            status_code=response.status_code,
            response=response,
        )

    def _should_retry(self, response: httpx.Response) -> bool:
        return response.status_code in RETRYABLE_STATUS_CODES

    def _retry_delay(self, attempt: int, response: httpx.Response | None) -> float:
        if response is not None:
            retry_after = response.headers.get("Retry-After")
            if retry_after is not None:
                try:
                    return max(float(retry_after), 0)
                except ValueError:
                    pass
        base = min(0.5 * (2**attempt), 30.0)
        return base * (0.5 + random.random())

    def _handle_response(self, response: httpx.Response) -> Any:
        if response.status_code >= 400:
            try:
                body = response.json()
                error = body.get("error", {})
                message = error.get("message", response.text)
            except Exception:
                message = response.text
            raise self._make_status_error(response, message)

        data = response.json()
        if isinstance(data, dict) and "result" in data:
            return data["result"]
        return data


class _SyncClient(_BaseClient):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._client = httpx.Client(
            base_url=self.base_url,
            headers=self._build_headers(),
            timeout=self.timeout,
        )

    def _request(
        self,
        service: str,
        action: str,
        *,
        body: dict[str, Any] | None = None,
    ) -> Any:
        url = self._build_url(service, action)
        last_exc: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                response = self._client.post(url, json=body or {})
            except httpx.TimeoutException as exc:
                last_exc = APITimeoutError(str(exc))
                if attempt < self.max_retries:
                    time.sleep(self._retry_delay(attempt, None))
                    continue
                raise last_exc from exc
            except httpx.ConnectError as exc:
                last_exc = APIConnectionError(str(exc))
                if attempt < self.max_retries:
                    time.sleep(self._retry_delay(attempt, None))
                    continue
                raise last_exc from exc

            if self._should_retry(response) and attempt < self.max_retries:
                time.sleep(self._retry_delay(attempt, response))
                continue

            return self._handle_response(response)

        assert last_exc is not None
        raise last_exc

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> _SyncClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class _AsyncClient(_BaseClient):
    def __init__(self, **kwargs: Any) -> None:
        super().__init__(**kwargs)
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=self._build_headers(),
            timeout=self.timeout,
        )

    async def _request(
        self,
        service: str,
        action: str,
        *,
        body: dict[str, Any] | None = None,
    ) -> Any:
        import asyncio

        url = self._build_url(service, action)
        payload = body or {}
        if self.namespace and "namespace" not in payload:
            payload["namespace"] = self.namespace
        last_exc: Exception | None = None

        for attempt in range(self.max_retries + 1):
            try:
                response = await self._client.post(url, json=payload)
            except httpx.TimeoutException as exc:
                last_exc = APITimeoutError(str(exc))
                if attempt < self.max_retries:
                    await asyncio.sleep(self._retry_delay(attempt, None))
                    continue
                raise last_exc from exc
            except httpx.ConnectError as exc:
                last_exc = APIConnectionError(str(exc))
                if attempt < self.max_retries:
                    await asyncio.sleep(self._retry_delay(attempt, None))
                    continue
                raise last_exc from exc

            if self._should_retry(response) and attempt < self.max_retries:
                await asyncio.sleep(self._retry_delay(attempt, response))
                continue

            return self._handle_response(response)

        assert last_exc is not None
        raise last_exc

    async def close(self) -> None:
        await self._client.aclose()

    async def __aenter__(self) -> _AsyncClient:
        return self

    async def __aexit__(self, *args: Any) -> None:
        await self.close()
