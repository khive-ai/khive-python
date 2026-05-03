from __future__ import annotations

from typing import Any

from khive._core.base_resource import SyncResource, AsyncResource, _build_body, _validate
from khive._types.enums import TrustTier
from .types import (
    CommSendResponse,
    CommListResponse,
    CommReadResponse,
    CommMarkReadResponse,
    CommThreadResponse,
    CommSearchResponse,
    CommArchiveResponse,
    CommDeleteResponse,
    CommDiscussResponse,
    CommOverviewResponse,
    CommMessagesSyncResponse,
    CommMessagesListResponse,
    CommMessagesSearchResponse,
    CommMessagesThreadsResponse,
    CommMessagesThreadResponse,
    CommMessagesSendResponse,
    CommRouteResponse,
    CommCheckBoundaryResponse,
)


class Communication(SyncResource):
    _service = "communication"

    def send(
        self,
        *,
        content: str,
        to: str,
        to_lambda: str | None = None,
        subject: str | None = None,
        from_: str | None = None,
        from_lambda: str | None = None,
        kind: str | None = None,
        thread_id: str | None = None,
    ) -> CommSendResponse:
        body = _build_body(
            content=content,
            to=to,
            to_lambda=to_lambda,
            subject=subject,
            from_lambda=from_lambda,
            kind=kind,
            thread_id=thread_id,
        )
        if from_ is not None:
            body["from"] = from_
        return CommSendResponse.model_validate(self._request("send", body=body))

    def list(
        self,
        *,
        lambda_id: str | None = None,
        status: str | None = None,
        direction: str | None = None,
        from_: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
    ) -> CommListResponse:
        body = _build_body(
            lambda_id=lambda_id,
            status=status,
            direction=direction,
            limit=limit,
            offset=offset,
        )
        if from_ is not None:
            body["from"] = from_
        return _validate(CommListResponse, self._request("list", body=body), list_key="messages")

    def read(self, *, message_id: str) -> CommReadResponse:
        body = _build_body(message_id=message_id)
        return CommReadResponse.model_validate(self._request("read", body=body))

    def mark_read(self, *, message_id: str) -> CommMarkReadResponse:
        body = _build_body(message_id=message_id)
        return CommMarkReadResponse.model_validate(self._request("mark_read", body=body))

    def thread(
        self,
        *,
        thread_id: str,
        limit: int | None = None,
    ) -> CommThreadResponse:
        body = _build_body(thread_id=thread_id, limit=limit)
        return _validate(CommThreadResponse, self._request("thread", body=body), list_key="messages")

    def search(
        self,
        *,
        query: str,
        lambda_id: str | None = None,
        limit: int | None = None,
    ) -> CommSearchResponse:
        body = _build_body(query=query, lambda_id=lambda_id, limit=limit)
        return _validate(CommSearchResponse, self._request("search", body=body), list_key="messages")

    def archive(self, *, message_id: str) -> CommArchiveResponse:
        body = _build_body(message_id=message_id)
        return CommArchiveResponse.model_validate(self._request("archive", body=body))

    def delete(self, *, message_id: str) -> CommDeleteResponse:
        body = _build_body(message_id=message_id)
        return CommDeleteResponse.model_validate(self._request("delete", body=body))

    def discuss(
        self,
        *,
        discuss_action: str,
        topic: str | None = None,
        content: str | None = None,
        participants: list[str] | None = None,
        discussion_id: str | None = None,
        position: str | None = None,
        status: str | None = None,
        limit: int | None = None,
        resolution: str | None = None,
    ) -> CommDiscussResponse:
        body = _build_body(
            discuss_action=discuss_action,
            topic=topic,
            content=content,
            participants=participants,
            discussion_id=discussion_id,
            position=position,
            status=status,
            limit=limit,
            resolution=resolution,
        )
        return CommDiscussResponse.model_validate(self._request("discuss", body=body))

    def overview(self, *, lambda_id: str | None = None) -> CommOverviewResponse:
        body = _build_body(lambda_id=lambda_id)
        return CommOverviewResponse.model_validate(self._request("overview", body=body))

    def messages_sync(
        self,
        *,
        source: str | None = None,
        limit: int | None = None,
    ) -> CommMessagesSyncResponse:
        body = _build_body(source=source, limit=limit)
        return CommMessagesSyncResponse.model_validate(self._request("messages_sync", body=body))

    def messages_list(
        self,
        *,
        source: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        unread_only: bool | None = None,
    ) -> CommMessagesListResponse:
        body = _build_body(
            source=source,
            limit=limit,
            offset=offset,
            unread_only=unread_only,
        )
        return _validate(CommMessagesListResponse, self._request("messages_list", body=body), list_key="messages")

    def messages_search(
        self,
        *,
        query: str,
        source: str | None = None,
        limit: int | None = None,
    ) -> CommMessagesSearchResponse:
        body = _build_body(query=query, source=source, limit=limit)
        return _validate(
            CommMessagesSearchResponse, self._request("messages_search", body=body), list_key="messages"
        )

    def messages_threads(
        self,
        *,
        source: str | None = None,
        limit: int | None = None,
    ) -> CommMessagesThreadsResponse:
        body = _build_body(source=source, limit=limit)
        return CommMessagesThreadsResponse.model_validate(
            self._request("messages_threads", body=body)
        )

    def messages_thread(
        self,
        *,
        thread_id: str,
        source: str | None = None,
        limit: int | None = None,
    ) -> CommMessagesThreadResponse:
        body = _build_body(thread_id=thread_id, source=source, limit=limit)
        return _validate(
            CommMessagesThreadResponse, self._request("messages_thread", body=body), list_key="messages"
        )

    def messages_send(
        self,
        *,
        to: str,
        content: str,
        source: str | None = None,
        subject: str | None = None,
        thread_id: str | None = None,
    ) -> CommMessagesSendResponse:
        body = _build_body(
            to=to,
            content=content,
            source=source,
            subject=subject,
            thread_id=thread_id,
        )
        return CommMessagesSendResponse.model_validate(self._request("messages_send", body=body))

    def route(
        self,
        *,
        message_id: str,
        contact_id: str | None = None,
        trust_tier: TrustTier | None = None,
    ) -> CommRouteResponse:
        body = _build_body(
            message_id=message_id,
            contact_id=contact_id,
            trust_tier=trust_tier,
        )
        return CommRouteResponse.model_validate(self._request("route", body=body))

    def check_boundary(
        self,
        *,
        content: str,
        allowed_topics: list[str] | None = None,
        restricted_topics: list[str] | None = None,
    ) -> CommCheckBoundaryResponse:
        body = _build_body(
            content=content,
            allowed_topics=allowed_topics,
            restricted_topics=restricted_topics,
        )
        return CommCheckBoundaryResponse.model_validate(self._request("check_boundary", body=body))


class AsyncCommunication(AsyncResource):
    _service = "communication"

    async def send(self, *, content: str, to: str, **kwargs: Any) -> CommSendResponse:
        from_ = kwargs.pop("from_", None)
        body = _build_body(content=content, to=to, **kwargs)
        if from_ is not None:
            body["from"] = from_
        return CommSendResponse.model_validate(await self._request("send", body=body))

    async def list(self, **kwargs: Any) -> CommListResponse:
        from_ = kwargs.pop("from_", None)
        body = _build_body(**kwargs)
        if from_ is not None:
            body["from"] = from_
        return _validate(CommListResponse, await self._request("list", body=body), list_key="messages")

    async def read(self, *, message_id: str) -> CommReadResponse:
        body = _build_body(message_id=message_id)
        return CommReadResponse.model_validate(await self._request("read", body=body))

    async def mark_read(self, *, message_id: str) -> CommMarkReadResponse:
        body = _build_body(message_id=message_id)
        return CommMarkReadResponse.model_validate(await self._request("mark_read", body=body))

    async def thread(self, *, thread_id: str, **kwargs: Any) -> CommThreadResponse:
        body = _build_body(thread_id=thread_id, **kwargs)
        return _validate(CommThreadResponse, await self._request("thread", body=body), list_key="messages")

    async def search(self, *, query: str, **kwargs: Any) -> CommSearchResponse:
        body = _build_body(query=query, **kwargs)
        return _validate(CommSearchResponse, await self._request("search", body=body), list_key="messages")

    async def archive(self, *, message_id: str) -> CommArchiveResponse:
        body = _build_body(message_id=message_id)
        return CommArchiveResponse.model_validate(await self._request("archive", body=body))

    async def delete(self, *, message_id: str) -> CommDeleteResponse:
        body = _build_body(message_id=message_id)
        return CommDeleteResponse.model_validate(await self._request("delete", body=body))

    async def discuss(self, *, discuss_action: str, **kwargs: Any) -> CommDiscussResponse:
        body = _build_body(discuss_action=discuss_action, **kwargs)
        return CommDiscussResponse.model_validate(await self._request("discuss", body=body))

    async def overview(self, **kwargs: Any) -> CommOverviewResponse:
        body = _build_body(**kwargs)
        return CommOverviewResponse.model_validate(await self._request("overview", body=body))

    async def messages_sync(self, **kwargs: Any) -> CommMessagesSyncResponse:
        body = _build_body(**kwargs)
        return CommMessagesSyncResponse.model_validate(
            await self._request("messages_sync", body=body)
        )

    async def messages_list(self, **kwargs: Any) -> CommMessagesListResponse:
        body = _build_body(**kwargs)
        return _validate(
            CommMessagesListResponse, await self._request("messages_list", body=body), list_key="messages"
        )

    async def messages_search(self, *, query: str, **kwargs: Any) -> CommMessagesSearchResponse:
        body = _build_body(query=query, **kwargs)
        return _validate(
            CommMessagesSearchResponse, await self._request("messages_search", body=body), list_key="messages"
        )

    async def messages_threads(self, **kwargs: Any) -> CommMessagesThreadsResponse:
        body = _build_body(**kwargs)
        return CommMessagesThreadsResponse.model_validate(
            await self._request("messages_threads", body=body)
        )

    async def messages_thread(
        self, *, thread_id: str, **kwargs: Any
    ) -> CommMessagesThreadResponse:
        body = _build_body(thread_id=thread_id, **kwargs)
        return _validate(
            CommMessagesThreadResponse, await self._request("messages_thread", body=body), list_key="messages"
        )

    async def messages_send(
        self, *, to: str, content: str, **kwargs: Any
    ) -> CommMessagesSendResponse:
        body = _build_body(to=to, content=content, **kwargs)
        return CommMessagesSendResponse.model_validate(
            await self._request("messages_send", body=body)
        )

    async def route(self, *, message_id: str, **kwargs: Any) -> CommRouteResponse:
        body = _build_body(message_id=message_id, **kwargs)
        return CommRouteResponse.model_validate(await self._request("route", body=body))

    async def check_boundary(self, *, content: str, **kwargs: Any) -> CommCheckBoundaryResponse:
        body = _build_body(content=content, **kwargs)
        return CommCheckBoundaryResponse.model_validate(
            await self._request("check_boundary", body=body)
        )
