from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class Message(BaseModel):
    id: str
    content: str
    from_: str | None = Field(default=None, alias="from")
    to: str | None = None
    subject: str | None = None
    kind: str | None = None
    status: str | None = None
    thread_id: str | None = None
    created_at: str | int | None = None

    model_config = {"populate_by_name": True}


class Discussion(BaseModel):
    id: str
    topic: str | None = None
    status: str | None = None
    participants: list[str] | None = None
    created_at: str | int | None = None


class CommSendResponse(BaseModel):
    id: str
    status: str | None = None


class CommListResponse(BaseModel):
    messages: list[Message] = Field(default_factory=list)
    total: int | None = None


class CommReadResponse(BaseModel):
    message: Message


class CommMarkReadResponse(BaseModel):
    message_id: str
    status: str | None = None


class CommThreadResponse(BaseModel):
    messages: list[Message] = Field(default_factory=list)


class CommSearchResponse(BaseModel):
    messages: list[Message] = Field(default_factory=list)


class CommArchiveResponse(BaseModel):
    message_id: str
    status: str | None = None


class CommDeleteResponse(BaseModel):
    message_id: str
    status: str | None = None


class CommDiscussResponse(BaseModel):
    discussion: Discussion | None = None
    discussions: list[Discussion] | None = None
    status: str | None = None


class CommOverviewResponse(BaseModel):
    unread: int | None = None
    total: int | None = None
    by_kind: dict[str, int] | None = None


class CommMessagesSyncResponse(BaseModel):
    synced: int | None = None
    status: str | None = None


class CommMessagesListResponse(BaseModel):
    messages: list[Message] = Field(default_factory=list)
    total: int | None = None


class CommMessagesSearchResponse(BaseModel):
    messages: list[Message] = Field(default_factory=list)


class CommMessagesThreadsResponse(BaseModel):
    threads: list[dict[str, Any]] = Field(default_factory=list)


class CommMessagesThreadResponse(BaseModel):
    messages: list[Message] = Field(default_factory=list)


class CommMessagesSendResponse(BaseModel):
    id: str
    status: str | None = None


class CommRouteResponse(BaseModel):
    message_id: str
    routed_to: str | None = None
    status: str | None = None


class CommCheckBoundaryResponse(BaseModel):
    allowed: bool | None = None
    violations: list[str] | None = None
