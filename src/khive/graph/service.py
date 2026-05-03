from __future__ import annotations

from typing import Any

from khive._core.base_resource import SyncResource, AsyncResource, _build_body, _validate
from .types import (
    GraphSearchResponse,
    GraphCreateResponse,
    GraphGetResponse,
    GraphDeleteResponse,
    GraphLinkResponse,
    GraphUnlinkResponse,
    GraphNeighborsResponse,
)


class Graph(SyncResource):
    _service = "graph"

    def search(
        self,
        *,
        query: str | None = None,
        name: str | None = None,
        type: str | None = None,
        entity_type: str | None = None,
        limit: int | None = None,
        linked_from: str | None = None,
    ) -> GraphSearchResponse:
        body = _build_body(
            query=query,
            name=name,
            type=type,
            entity_type=entity_type,
            limit=limit,
            linked_from=linked_from,
        )
        return _validate(GraphSearchResponse, self._request("search", body=body), list_key="nodes")

    def create(
        self,
        *,
        type: str,
        name: str,
        entity_type: str | None = None,
        properties: dict[str, Any] | None = None,
        role: str | None = None,
        industry: str | None = None,
    ) -> GraphCreateResponse:
        body = _build_body(
            type=type,
            name=name,
            entity_type=entity_type,
            properties=properties,
            role=role,
            industry=industry,
        )
        return GraphCreateResponse.model_validate(self._request("create", body=body))

    def get(self, *, id: str) -> GraphGetResponse:
        body = _build_body(id=id)
        return GraphGetResponse.model_validate(self._request("get", body=body))

    def delete(self, *, id: str) -> GraphDeleteResponse:
        body = _build_body(id=id)
        return GraphDeleteResponse.model_validate(self._request("delete", body=body))

    def link(
        self,
        *,
        source: str,
        target: str,
        relation: str,
    ) -> GraphLinkResponse:
        body = _build_body(source=source, target=target, relation=relation)
        return GraphLinkResponse.model_validate(self._request("link", body=body))

    def unlink(
        self,
        *,
        source: str,
        target: str,
        relation: str | None = None,
    ) -> GraphUnlinkResponse:
        body = _build_body(source=source, target=target, relation=relation)
        return GraphUnlinkResponse.model_validate(self._request("unlink", body=body))

    def neighbors(
        self,
        *,
        id: str,
        relation: str | None = None,
        direction: str | None = None,
    ) -> GraphNeighborsResponse:
        body = _build_body(id=id, relation=relation, direction=direction)
        return _validate(GraphNeighborsResponse, self._request("neighbors", body=body), list_key="nodes")


class AsyncGraph(AsyncResource):
    _service = "graph"

    async def search(self, **kwargs: Any) -> GraphSearchResponse:
        body = _build_body(**kwargs)
        return _validate(GraphSearchResponse, await self._request("search", body=body), list_key="nodes")

    async def create(self, *, type: str, name: str, **kwargs: Any) -> GraphCreateResponse:
        body = _build_body(type=type, name=name, **kwargs)
        return GraphCreateResponse.model_validate(await self._request("create", body=body))

    async def get(self, *, id: str) -> GraphGetResponse:
        body = _build_body(id=id)
        return GraphGetResponse.model_validate(await self._request("get", body=body))

    async def delete(self, *, id: str) -> GraphDeleteResponse:
        body = _build_body(id=id)
        return GraphDeleteResponse.model_validate(await self._request("delete", body=body))

    async def link(self, *, source: str, target: str, relation: str) -> GraphLinkResponse:
        body = _build_body(source=source, target=target, relation=relation)
        return GraphLinkResponse.model_validate(await self._request("link", body=body))

    async def unlink(self, *, source: str, target: str, **kwargs: Any) -> GraphUnlinkResponse:
        body = _build_body(source=source, target=target, **kwargs)
        return GraphUnlinkResponse.model_validate(await self._request("unlink", body=body))

    async def neighbors(self, *, id: str, **kwargs: Any) -> GraphNeighborsResponse:
        body = _build_body(id=id, **kwargs)
        return _validate(GraphNeighborsResponse, await self._request("neighbors", body=body), list_key="nodes")
