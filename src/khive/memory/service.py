from __future__ import annotations

from typing import Any

from khive._core.base_resource import SyncResource, AsyncResource, _build_body, _validate
from khive._types.enums import MemoryType, FeedbackSignal, NoteChainKind
from .types import (
    NoteTarget,
    MemoryRecallResponse,
    MemoryRememberResponse,
    MemoryUpdateResponse,
    MemoryForgetResponse,
    MemoryForgetBatchResponse,
    MemoryListResponse,
    MemoryFeedbackResponse,
    MemoryStatsResponse,
    NoteCreateResponse,
    NoteCorrectResponse,
    NoteChainResponse,
)


class Memory(SyncResource):
    _service = "memory"

    def recall(
        self,
        *,
        query: str,
        limit: int | None = None,
        token_budget: int | None = None,
        min_score: float | None = None,
        content: str | None = None,
        memory_type: MemoryType | None = None,
        lambda_id: str | None = None,
        tags: list[str] | None = None,
        search: str | None = None,
        weights: dict[str, Any] | None = None,
        source: str | None = None,
        force: bool | None = None,
        scope: str | None = None,
        session_id: str | None = None,
        task_id: str | None = None,
        exclude_ids: list[str] | None = None,
        entity_names: list[str] | None = None,
        in_context_ids: list[str] | None = None,
    ) -> MemoryRecallResponse:
        body = _build_body(
            query=query,
            limit=limit,
            token_budget=token_budget,
            min_score=min_score,
            content=content,
            memory_type=memory_type,
            lambda_id=lambda_id,
            tags=tags,
            search=search,
            weights=weights,
            source=source,
            force=force,
            scope=scope,
            session_id=session_id,
            task_id=task_id,
            exclude_ids=exclude_ids,
            entity_names=entity_names,
            in_context_ids=in_context_ids,
        )
        raw = self._request("recall", body=body)
        if isinstance(raw, list):
            items = []
            for entry in raw:
                if isinstance(entry, dict) and "memory" in entry:
                    item = entry["memory"]
                    if "score" in entry:
                        item["score"] = entry["score"]
                    items.append(item)
                else:
                    items.append(entry)
            raw = {"items": items}
        return MemoryRecallResponse.model_validate(raw)

    def remember(
        self,
        *,
        content: str,
        memory_type: MemoryType | None = None,
        importance: float | None = None,
        source: str | None = None,
        context_ids: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        namespace: str | None = None,
        tags: list[str] | None = None,
        decay_factor: float | None = None,
    ) -> MemoryRememberResponse:
        body = _build_body(
            content=content,
            memory_type=memory_type,
            importance=importance,
            source=source,
            context_ids=context_ids,
            metadata=metadata,
            namespace=namespace,
            tags=tags,
            decay_factor=decay_factor,
        )
        return MemoryRememberResponse.model_validate(self._request("remember", body=body))

    def update(
        self,
        *,
        id: str,
        content: str | None = None,
        importance: float | None = None,
        source: str | None = None,
        memory_type: MemoryType | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> MemoryUpdateResponse:
        body = _build_body(
            id=id,
            content=content,
            importance=importance,
            source=source,
            memory_type=memory_type,
            metadata=metadata,
        )
        return MemoryUpdateResponse.model_validate(self._request("update", body=body))

    def forget(self, *, id: str) -> MemoryForgetResponse:
        body = _build_body(id=id)
        return MemoryForgetResponse.model_validate(self._request("forget", body=body))

    def forget_batch(
        self,
        *,
        source: str | None = None,
        content_prefix: str | None = None,
        dry_run: bool | None = None,
    ) -> MemoryForgetBatchResponse:
        body = _build_body(
            source=source,
            content_prefix=content_prefix,
            dry_run=dry_run,
        )
        return MemoryForgetBatchResponse.model_validate(self._request("forget_batch", body=body))

    def list(
        self,
        *,
        limit: int | None = None,
        offset: int | None = None,
        memory_type: MemoryType | None = None,
        source: str | None = None,
    ) -> MemoryListResponse:
        body = _build_body(
            limit=limit,
            offset=offset,
            memory_type=memory_type,
            source=source,
        )
        return _validate(MemoryListResponse, self._request("list", body=body))

    def feedback(
        self,
        *,
        memory_ids: list[str],
        signal: FeedbackSignal,
    ) -> MemoryFeedbackResponse:
        body = _build_body(memory_ids=memory_ids, signal=signal)
        return MemoryFeedbackResponse.model_validate(self._request("feedback", body=body))

    def stats(self) -> MemoryStatsResponse:
        return MemoryStatsResponse.model_validate(self._request("stats", body={}))

    def note_create(
        self,
        *,
        targets: list[NoteTarget],
        content: str,
        quality_scores: dict[str, Any] | None = None,
        lambda_id: str | None = None,
        salience: float | None = None,
        decay_factor: float | None = None,
    ) -> NoteCreateResponse:
        body = _build_body(
            targets=targets,
            content=content,
            quality_scores=quality_scores,
            lambda_id=lambda_id,
            salience=salience,
            decay_factor=decay_factor,
        )
        return NoteCreateResponse.model_validate(self._request("note.create", body=body))

    def note_correct(
        self,
        *,
        prior_note_id: str,
        content: str,
        additional_targets: list[NoteTarget] | None = None,
        chain_kind: NoteChainKind | None = None,
        lambda_id: str | None = None,
    ) -> NoteCorrectResponse:
        body = _build_body(
            prior_note_id=prior_note_id,
            content=content,
            additional_targets=additional_targets,
            chain_kind=chain_kind,
            lambda_id=lambda_id,
        )
        return NoteCorrectResponse.model_validate(self._request("note.correct", body=body))

    def note_chain(
        self,
        *,
        target_id: str,
        target_kind: str,
        as_of: str | None = None,
    ) -> NoteChainResponse:
        body = _build_body(
            target_id=target_id,
            target_kind=target_kind,
            as_of=as_of,
        )
        return NoteChainResponse.model_validate(self._request("note.chain", body=body))


class AsyncMemory(AsyncResource):
    _service = "memory"

    async def recall(self, *, query: str, **kwargs: Any) -> MemoryRecallResponse:
        body = _build_body(query=query, **kwargs)
        raw = await self._request("recall", body=body)
        if isinstance(raw, list):
            items = []
            for entry in raw:
                if isinstance(entry, dict) and "memory" in entry:
                    item = entry["memory"]
                    if "score" in entry:
                        item["score"] = entry["score"]
                    items.append(item)
                else:
                    items.append(entry)
            raw = {"items": items}
        return MemoryRecallResponse.model_validate(raw)

    async def remember(self, *, content: str, **kwargs: Any) -> MemoryRememberResponse:
        body = _build_body(content=content, **kwargs)
        return MemoryRememberResponse.model_validate(await self._request("remember", body=body))

    async def update(self, *, id: str, **kwargs: Any) -> MemoryUpdateResponse:
        body = _build_body(id=id, **kwargs)
        return MemoryUpdateResponse.model_validate(await self._request("update", body=body))

    async def forget(self, *, id: str) -> MemoryForgetResponse:
        body = _build_body(id=id)
        return MemoryForgetResponse.model_validate(await self._request("forget", body=body))

    async def forget_batch(self, **kwargs: Any) -> MemoryForgetBatchResponse:
        body = _build_body(**kwargs)
        return MemoryForgetBatchResponse.model_validate(
            await self._request("forget_batch", body=body)
        )

    async def list(self, **kwargs: Any) -> MemoryListResponse:
        body = _build_body(**kwargs)
        return _validate(MemoryListResponse, await self._request("list", body=body))

    async def feedback(
        self, *, memory_ids: list[str], signal: FeedbackSignal
    ) -> MemoryFeedbackResponse:
        body = _build_body(memory_ids=memory_ids, signal=signal)
        return MemoryFeedbackResponse.model_validate(await self._request("feedback", body=body))

    async def stats(self) -> MemoryStatsResponse:
        return MemoryStatsResponse.model_validate(await self._request("stats", body={}))

    async def note_create(
        self, *, targets: list[NoteTarget], content: str, **kwargs: Any
    ) -> NoteCreateResponse:
        body = _build_body(targets=targets, content=content, **kwargs)
        return NoteCreateResponse.model_validate(await self._request("note.create", body=body))

    async def note_correct(
        self, *, prior_note_id: str, content: str, **kwargs: Any
    ) -> NoteCorrectResponse:
        body = _build_body(prior_note_id=prior_note_id, content=content, **kwargs)
        return NoteCorrectResponse.model_validate(await self._request("note.correct", body=body))

    async def note_chain(
        self, *, target_id: str, target_kind: str, **kwargs: Any
    ) -> NoteChainResponse:
        body = _build_body(target_id=target_id, target_kind=target_kind, **kwargs)
        return NoteChainResponse.model_validate(await self._request("note.chain", body=body))
