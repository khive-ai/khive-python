from __future__ import annotations

import pytest
from pydantic import ValidationError

from khive._types.enums import (
    MemoryType,
    FeedbackSignal,
    NoteChainKind,
    TrustTier,
    Priority,
    GtdStatus,
    KanbanStatus,
    EnergyLevel,
    EventKind,
    AreaStatus,
    ProjectStatus,
)
from khive.memory.types import (
    MemoryItem,
    NoteTarget,
    Note,
    MemoryRecallResponse,
    MemoryRememberResponse,
    MemoryStatsResponse,
)
from khive.graph.types import GraphNode, GraphEdge, GraphSearchResponse
from khive.work.types import (
    WorkItem,
    ScheduleEvent,
    Area,
    Decision,
    WorkListResponse,
)
from khive.communication.types import Message


class TestMemoryModels:
    def test_memory_item_valid(self):
        item = MemoryItem(id="m1", content="test content")
        assert item.id == "m1"
        assert item.content == "test content"

    def test_memory_item_full(self):
        item = MemoryItem(
            id="m1",
            content="full item",
            memory_type=MemoryType.EPISODIC,
            importance=0.8,
            source="test",
            tags=["a", "b"],
            metadata={"k": "v"},
            score=0.95,
        )
        assert item.memory_type == MemoryType.EPISODIC
        assert item.importance == 0.8
        assert item.tags == ["a", "b"]

    def test_memory_item_defaults(self):
        item = MemoryItem(id="m1", content="test")
        assert item.memory_type is None
        assert item.importance is None
        assert item.source is None
        assert item.tags is None
        assert item.metadata is None
        assert item.score is None

    def test_memory_item_defaults_to_empty(self):
        item = MemoryItem(id="m1")
        assert item.content == ""

    def test_note_target_valid(self):
        target = NoteTarget(kind="memory", id="m1")
        assert target.kind == "memory"
        assert target.id == "m1"

    def test_note_target_missing_field(self):
        with pytest.raises(ValidationError):
            NoteTarget(kind="memory")  # missing id

    def test_note_valid(self):
        note = Note(id="n1", content="observation")
        assert note.id == "n1"
        assert note.targets is None
        assert note.salience is None

    def test_recall_response_default_items(self):
        resp = MemoryRecallResponse()
        assert resp.items == []

    def test_recall_response_with_items(self):
        resp = MemoryRecallResponse.model_validate({"items": [{"id": "m1", "content": "test"}]})
        assert len(resp.items) == 1
        assert isinstance(resp.items[0], MemoryItem)

    def test_remember_response(self):
        resp = MemoryRememberResponse(id="m1", status="created")
        assert resp.id == "m1"
        assert resp.status == "created"

    def test_stats_response(self):
        resp = MemoryStatsResponse(total=100, by_type={"episodic": 60})
        assert resp.total == 100


class TestGraphModels:
    def test_graph_node_valid(self):
        node = GraphNode(id="n1", type="person", name="Alice")
        assert node.id == "n1"
        assert node.type == "person"
        assert node.name == "Alice"

    def test_graph_node_defaults(self):
        node = GraphNode(id="n1", type="org", name="Acme")
        assert node.entity_type is None
        assert node.properties is None
        assert node.role is None
        assert node.industry is None

    def test_graph_node_defaults_to_empty(self):
        node = GraphNode(id="n1", type="person")
        assert node.name == ""

    def test_graph_edge_valid(self):
        edge = GraphEdge(source="n1", target="n2", relation="knows")
        assert edge.source == "n1"
        assert edge.relation == "knows"

    def test_graph_search_response_default(self):
        resp = GraphSearchResponse()
        assert resp.nodes == []


class TestWorkModels:
    def test_work_item_valid(self):
        item = WorkItem(id="w1", title="Fix bug")
        assert item.id == "w1"
        assert item.title == "Fix bug"

    def test_work_item_with_enums(self):
        item = WorkItem(
            id="w1",
            title="Urgent",
            priority=Priority.P0,
            status=KanbanStatus.IN_PROGRESS,
            gtd_status=GtdStatus.NEXT,
            energy=EnergyLevel.HIGH,
        )
        assert item.priority == Priority.P0
        assert item.status == KanbanStatus.IN_PROGRESS

    def test_work_item_defaults(self):
        item = WorkItem(id="w1", title="Task")
        assert item.content is None
        assert item.priority is None
        assert item.assignee is None
        assert item.completed_at is None

    def test_schedule_event(self):
        event = ScheduleEvent(
            id="e1",
            title="Meeting",
            start="2026-05-01T09:00:00",
            kind=EventKind.MEETING,
        )
        assert event.kind == EventKind.MEETING
        assert event.end is None

    def test_area(self):
        area = Area(id="a1", name="Engineering", status=AreaStatus.ACTIVE)
        assert area.status == AreaStatus.ACTIVE

    def test_decision(self):
        decision = Decision(
            id="d1",
            title="Framework choice",
            options=["React", "Vue"],
            choice="React",
        )
        assert decision.options == ["React", "Vue"]

    def test_work_list_response_default(self):
        resp = WorkListResponse()
        assert resp.items == []
        assert resp.total is None


class TestCommunicationModels:
    def test_message_with_alias(self):
        msg = Message.model_validate(
            {
                "id": "msg-1",
                "content": "hello",
                "from": "lambda:leo",
                "to": "lambda:khive",
            }
        )
        assert msg.id == "msg-1"
        assert msg.from_ == "lambda:leo"
        assert msg.to == "lambda:khive"

    def test_message_defaults(self):
        msg = Message(id="msg-1", content="hello")
        assert msg.from_ is None
        assert msg.to is None
        assert msg.subject is None
        assert msg.status is None


class TestEnumValues:
    def test_memory_type(self):
        assert MemoryType.EPISODIC.value == "episodic"
        assert MemoryType.SEMANTIC.value == "semantic"

    def test_feedback_signal(self):
        assert FeedbackSignal.POSITIVE.value == "positive"
        assert FeedbackSignal.NEGATIVE.value == "negative"

    def test_note_chain_kind(self):
        assert NoteChainKind.SUPERSEDES.value == "supersedes"
        assert NoteChainKind.SIGNAL_CONTRIBUTION.value == "signal_contribution"

    def test_trust_tier(self):
        assert len(TrustTier) == 5
        assert TrustTier.BLOCKED.value == "blocked"

    def test_priority_values(self):
        assert [p.value for p in Priority] == ["p0", "p1", "p2", "p3"]

    def test_gtd_status(self):
        assert len(GtdStatus) == 6
        assert GtdStatus.SCHEDULED.value == "scheduled"

    def test_kanban_status(self):
        assert KanbanStatus.IN_PROGRESS.value == "in_progress"

    def test_energy_level(self):
        assert len(EnergyLevel) == 3

    def test_event_kind(self):
        values = {e.value for e in EventKind}
        assert "meeting" in values
        assert "time_block" in values

    def test_area_status(self):
        assert AreaStatus.ACTIVE.value == "active"
        assert AreaStatus.ARCHIVED.value == "archived"

    def test_project_status(self):
        assert len(ProjectStatus) == 4
        assert ProjectStatus.ON_HOLD.value == "on_hold"

    def test_all_enums_are_str(self):
        for enum_cls in (
            MemoryType,
            FeedbackSignal,
            NoteChainKind,
            TrustTier,
            Priority,
            GtdStatus,
            KanbanStatus,
            EnergyLevel,
            EventKind,
            AreaStatus,
            ProjectStatus,
        ):
            for member in enum_cls:
                assert isinstance(member.value, str)
                assert isinstance(member, str)
