from __future__ import annotations

from khive._types.enums import Priority, GtdStatus, EnergyLevel, EventKind
from khive.work.types import (
    WorkAssignResponse,
    WorkListResponse,
    WorkCompleteResponse,
    WorkScheduleAddResponse,
    WorkDecideResponse,
)


class TestWorkAssign:
    def test_assign_basic(self, sync_client, transport):
        transport.add_response("work.assign", result={"id": "w1", "status": "created"})
        result = sync_client.work.assign(title="Fix bug")
        assert isinstance(result, WorkAssignResponse)
        assert result.id == "w1"
        body = transport.last_body
        assert body["title"] == "Fix bug"

    def test_assign_with_priority_enum(self, sync_client, transport):
        transport.add_response("work.assign", result={"id": "w2", "status": "created"})
        sync_client.work.assign(
            title="Urgent task",
            priority=Priority.P0,
            energy=EnergyLevel.HIGH,
            gtd_status=GtdStatus.NEXT,
        )
        body = transport.last_body
        assert body["title"] == "Urgent task"
        assert body["priority"] == "p0"
        assert body["energy"] == "high"
        assert body["gtd_status"] == "next"

    def test_assign_with_all_params(self, sync_client, transport):
        transport.add_response("work.assign", result={"id": "w3", "status": "created"})
        sync_client.work.assign(
            title="Full task",
            content="detailed description",
            priority=Priority.P1,
            assignee="lambda:khive",
            context="from meeting",
        )
        body = transport.last_body
        assert body["content"] == "detailed description"
        assert body["assignee"] == "lambda:khive"
        assert body["context"] == "from meeting"


class TestWorkList:
    def test_list_all(self, sync_client, transport):
        transport.add_response(
            "work.list",
            result={
                "items": [
                    {"id": "w1", "title": "Task 1"},
                    {"id": "w2", "title": "Task 2"},
                ],
                "total": 2,
            },
        )
        result = sync_client.work.list()
        assert isinstance(result, WorkListResponse)
        assert len(result.items) == 2
        assert result.total == 2

    def test_list_with_filters(self, sync_client, transport):
        transport.add_response("work.list", result={"items": [], "total": 0})
        sync_client.work.list(status="in_progress", priority=Priority.P1, limit=5)
        body = transport.last_body
        assert body["status"] == "in_progress"
        assert body["priority"] == "p1"
        assert body["limit"] == 5


class TestWorkComplete:
    def test_complete(self, sync_client, transport):
        transport.add_response("work.complete", result={"id": "w1", "status": "completed"})
        result = sync_client.work.complete(id="w1", notes="done")
        assert isinstance(result, WorkCompleteResponse)
        assert result.id == "w1"
        assert result.status == "completed"
        body = transport.last_body
        assert body["id"] == "w1"
        assert body["notes"] == "done"


class TestWorkSchedule:
    def test_schedule_add(self, sync_client, transport):
        transport.add_response("work.schedule_add", result={"id": "e1", "status": "created"})
        result = sync_client.work.schedule_add(
            title="Standup",
            start="2026-05-01T09:00:00",
            kind=EventKind.MEETING,
            notes="daily standup",
        )
        assert isinstance(result, WorkScheduleAddResponse)
        assert result.id == "e1"
        body = transport.last_body
        assert body["title"] == "Standup"
        assert body["start"] == "2026-05-01T09:00:00"
        assert body["kind"] == "meeting"
        assert body["notes"] == "daily standup"


class TestWorkDecisions:
    def test_decide(self, sync_client, transport):
        transport.add_response(
            "work.decide",
            result={"id": "d1", "choice": "option_a", "status": "resolved"},
        )
        result = sync_client.work.decide(id="d1", choice="option_a", rationale="best approach")
        assert isinstance(result, WorkDecideResponse)
        assert result.choice == "option_a"
        body = transport.last_body
        assert body["rationale"] == "best approach"


class TestAsyncWork:
    async def test_async_assign(self, async_client, transport):
        transport.add_response("work.assign", result={"id": "aw1", "status": "created"})
        result = await async_client.work.assign(title="Async task")
        assert result.id == "aw1"

    async def test_async_list(self, async_client, transport):
        transport.add_response(
            "work.list",
            result={"items": [{"id": "w1", "title": "Task"}], "total": 1},
        )
        result = await async_client.work.list()
        assert len(result.items) == 1

    async def test_async_complete(self, async_client, transport):
        transport.add_response("work.complete", result={"id": "w1", "status": "completed"})
        result = await async_client.work.complete(id="w1")
        assert result.status == "completed"
