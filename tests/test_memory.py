from __future__ import annotations


from khive._types.enums import MemoryType, FeedbackSignal
from khive.memory.types import (
    NoteTarget,
    MemoryRecallResponse,
    MemoryRememberResponse,
    MemoryListResponse,
    MemoryStatsResponse,
    NoteCreateResponse,
    NoteChainResponse,
)


class TestMemoryRecall:
    def test_recall_basic(self, sync_client, transport):
        transport.add_response(
            "memory.recall",
            result={
                "items": [
                    {"id": "m1", "content": "project status update", "score": 0.95},
                    {"id": "m2", "content": "meeting notes", "score": 0.82},
                ]
            },
        )
        result = sync_client.memory.recall(query="project status")
        assert isinstance(result, MemoryRecallResponse)
        assert len(result.items) == 2
        assert result.items[0].id == "m1"
        assert result.items[0].content == "project status update"
        assert result.items[0].score == 0.95
        body = transport.last_body
        assert body["query"] == "project status"

    def test_recall_with_optional_params(self, sync_client, transport):
        transport.add_response("memory.recall", result={"items": []})
        sync_client.memory.recall(
            query="test",
            limit=5,
            min_score=0.5,
            memory_type=MemoryType.EPISODIC,
            tags=["work"],
        )
        body = transport.last_body
        assert body["query"] == "test"
        assert body["limit"] == 5
        assert body["min_score"] == 0.5
        assert body["memory_type"] == "episodic"
        assert body["tags"] == ["work"]

    def test_recall_omits_none_params(self, sync_client, transport):
        transport.add_response("memory.recall", result={"items": []})
        sync_client.memory.recall(query="test")
        body = transport.last_body
        assert "limit" not in body
        assert "min_score" not in body
        assert "memory_type" not in body


class TestMemoryRemember:
    def test_remember_minimal(self, sync_client, transport):
        transport.add_response("memory.remember", result={"id": "new-1", "status": "created"})
        result = sync_client.memory.remember(content="important fact")
        assert isinstance(result, MemoryRememberResponse)
        assert result.id == "new-1"
        assert result.status == "created"
        body = transport.last_body
        assert body["content"] == "important fact"

    def test_remember_all_params(self, sync_client, transport):
        transport.add_response("memory.remember", result={"id": "new-2", "status": "created"})
        sync_client.memory.remember(
            content="detailed memory",
            memory_type=MemoryType.SEMANTIC,
            importance=0.9,
            source="test-agent",
            tags=["critical", "project"],
            namespace="lambda:test",
            decay_factor=0.01,
            metadata={"key": "value"},
        )
        body = transport.last_body
        assert body["content"] == "detailed memory"
        assert body["memory_type"] == "semantic"
        assert body["importance"] == 0.9
        assert body["source"] == "test-agent"
        assert body["tags"] == ["critical", "project"]
        assert body["namespace"] == "lambda:test"
        assert body["decay_factor"] == 0.01
        assert body["metadata"] == {"key": "value"}


class TestMemoryList:
    def test_list_with_filter(self, sync_client, transport):
        transport.add_response(
            "memory.list",
            result={
                "items": [{"id": "m1", "content": "test"}],
                "total": 1,
            },
        )
        result = sync_client.memory.list(memory_type=MemoryType.EPISODIC, limit=10)
        assert isinstance(result, MemoryListResponse)
        assert result.total == 1
        assert len(result.items) == 1
        body = transport.last_body
        assert body["memory_type"] == "episodic"
        assert body["limit"] == 10


class TestMemoryStats:
    def test_stats(self, sync_client, transport):
        transport.add_response(
            "memory.stats",
            result={"total": 150, "by_type": {"episodic": 100, "semantic": 50}},
        )
        result = sync_client.memory.stats()
        assert isinstance(result, MemoryStatsResponse)
        assert result.total == 150
        assert result.by_type == {"episodic": 100, "semantic": 50}


class TestMemoryFeedback:
    def test_feedback(self, sync_client, transport):
        transport.add_response("memory.feedback", result={"updated": 2})
        result = sync_client.memory.feedback(
            memory_ids=["m1", "m2"], signal=FeedbackSignal.POSITIVE
        )
        body = transport.last_body
        assert body["memory_ids"] == ["m1", "m2"]
        assert body["signal"] == "positive"
        assert result.updated == 2


class TestMemoryNotes:
    def test_note_create_sends_dotted_action(self, sync_client, transport):
        transport.add_response("memory.note.create", result={"id": "n1", "status": "created"})
        targets = [NoteTarget(kind="memory", id="m1")]
        result = sync_client.memory.note_create(targets=targets, content="observation")
        assert isinstance(result, NoteCreateResponse)
        assert result.id == "n1"
        body = transport.last_body
        assert body["targets"] == [{"kind": "memory", "id": "m1"}]
        assert body["content"] == "observation"
        url = str(transport.last_request.url)
        assert "note.create" in url

    def test_note_chain(self, sync_client, transport):
        transport.add_response(
            "memory.note.chain",
            result={"notes": [{"id": "n1", "content": "first note"}]},
        )
        result = sync_client.memory.note_chain(target_id="m1", target_kind="memory")
        assert isinstance(result, NoteChainResponse)
        assert len(result.notes) == 1


class TestAsyncMemory:
    async def test_async_recall(self, async_client, transport):
        transport.add_response(
            "memory.recall",
            result={"items": [{"id": "m1", "content": "async test"}]},
        )
        result = await async_client.memory.recall(query="async test")
        assert len(result.items) == 1
        assert result.items[0].content == "async test"

    async def test_async_remember(self, async_client, transport):
        transport.add_response("memory.remember", result={"id": "a1", "status": "created"})
        result = await async_client.memory.remember(content="async memory")
        assert result.id == "a1"

    async def test_async_stats(self, async_client, transport):
        transport.add_response("memory.stats", result={"total": 42})
        result = await async_client.memory.stats()
        assert result.total == 42

    async def test_async_note_create(self, async_client, transport):
        transport.add_response("memory.note.create", result={"id": "n1", "status": "created"})
        targets = [NoteTarget(kind="memory", id="m1")]
        result = await async_client.memory.note_create(targets=targets, content="async note")
        assert result.id == "n1"
