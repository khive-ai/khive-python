from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class GraphNode(BaseModel):
    model_config = {"extra": "allow"}

    id: str = ""
    type: str = ""
    name: str = ""
    entity_type: str | None = None
    properties: dict[str, Any] | None = None
    role: str | None = None
    industry: str | None = None
    created_at: str | int | None = None


class GraphEdge(BaseModel):
    model_config = {"extra": "allow"}

    source: str
    target: str
    relation: str
    created_at: str | int | None = None


class GraphSearchResponse(BaseModel):
    model_config = {"extra": "allow"}

    nodes: list[dict[str, Any]] = Field(default_factory=list)


class GraphCreateResponse(BaseModel):
    model_config = {"extra": "allow"}

    id: str
    status: str | None = None


class GraphGetResponse(BaseModel):
    model_config = {"extra": "allow"}

    node: dict[str, Any] | None = None


class GraphDeleteResponse(BaseModel):
    model_config = {"extra": "allow"}

    id: str
    status: str | None = None


class GraphLinkResponse(BaseModel):
    model_config = {"extra": "allow"}

    source: str = ""
    target: str = ""
    relation: str = ""
    status: str | None = None


class GraphUnlinkResponse(BaseModel):
    model_config = {"extra": "allow"}

    source: str = ""
    target: str = ""
    status: str | None = None


class GraphNeighborsResponse(BaseModel):
    model_config = {"extra": "allow"}

    nodes: list[dict[str, Any]] = Field(default_factory=list)
    edges: list[dict[str, Any]] | None = None
