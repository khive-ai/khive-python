from __future__ import annotations

from typing import Any, TypeVar, TYPE_CHECKING

from pydantic import BaseModel

if TYPE_CHECKING:
    from khive._core.base_client import _SyncClient, _AsyncClient

T = TypeVar("T", bound=BaseModel)


def _build_body(**kwargs: Any) -> dict[str, Any]:
    body: dict[str, Any] = {}
    for key, value in kwargs.items():
        if value is None:
            continue
        if isinstance(value, BaseModel):
            body[key] = value.model_dump()
        elif isinstance(value, list) and value and isinstance(value[0], BaseModel):
            body[key] = [item.model_dump() for item in value]
        else:
            body[key] = value
    return body


def _validate(model: type[T], raw: Any, list_key: str = "items") -> T:
    if isinstance(raw, list):
        raw = {list_key: raw}
    return model.model_validate(raw)


class SyncResource:
    _service: str

    def __init__(self, client: _SyncClient) -> None:
        self._client = client

    def _request(self, action: str, *, body: dict[str, Any] | None = None) -> Any:
        return self._client._request(self._service, action, body=body)


class AsyncResource:
    _service: str

    def __init__(self, client: _AsyncClient) -> None:
        self._client = client

    async def _request(self, action: str, *, body: dict[str, Any] | None = None) -> Any:
        return await self._client._request(self._service, action, body=body)
