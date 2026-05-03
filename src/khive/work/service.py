from __future__ import annotations

from typing import Any

from khive._core.base_resource import SyncResource, AsyncResource, _build_body, _validate
from khive._types.enums import (
    Priority,
    GtdStatus,
    KanbanStatus,
    EnergyLevel,
    EventKind,
    AreaStatus,
    ProjectStatus,
)
from .types import (
    WorkListResponse,
    WorkNextResponse,
    WorkAssignResponse,
    WorkUpdateResponse,
    WorkCompleteResponse,
    WorkDeleteResponse,
    WorkTaskHandoffResponse,
    WorkTaskArchiveResponse,
    WorkScheduleListResponse,
    WorkScheduleAddResponse,
    WorkScheduleTodayResponse,
    WorkScheduleDeleteResponse,
    WorkScheduleSyncResponse,
    WorkScheduleGetResponse,
    WorkScheduleUpdateResponse,
    WorkAreasResponse,
    WorkAreaGetResponse,
    WorkAreaCreateResponse,
    WorkAreaUpdateResponse,
    WorkProjectCreateResponse,
    WorkProjectUpdateResponse,
    WorkProjectAssignResponse,
    WorkQueueDecisionResponse,
    WorkDecisionsResponse,
    WorkDecideResponse,
)


class Work(SyncResource):
    _service = "work"

    def list(
        self,
        *,
        status: str | None = None,
        priority: Priority | None = None,
        assignee: str | None = None,
        limit: int | None = None,
        offset: int | None = None,
        area_id: str | None = None,
        project_id: str | None = None,
    ) -> WorkListResponse:
        body = _build_body(
            status=status,
            priority=priority,
            assignee=assignee,
            limit=limit,
            offset=offset,
            area_id=area_id,
            project_id=project_id,
        )
        return _validate(WorkListResponse, self._request("list", body=body))

    def next(
        self,
        *,
        assignee: str | None = None,
        limit: int | None = None,
    ) -> WorkNextResponse:
        body = _build_body(assignee=assignee, limit=limit)
        return _validate(WorkNextResponse, self._request("next", body=body))

    def assign(
        self,
        *,
        title: str,
        content: str | None = None,
        priority: Priority | None = None,
        energy: EnergyLevel | None = None,
        gtd_status: GtdStatus | None = None,
        gtd: str | None = None,
        assignee: str | None = None,
        context: str | None = None,
        source_message_id: str | None = None,
    ) -> WorkAssignResponse:
        body = _build_body(
            title=title,
            content=content,
            priority=priority,
            energy=energy,
            gtd_status=gtd_status,
            gtd=gtd,
            assignee=assignee,
            context=context,
            source_message_id=source_message_id,
        )
        return WorkAssignResponse.model_validate(self._request("assign", body=body))

    def update(
        self,
        *,
        id: str,
        title: str | None = None,
        content: str | None = None,
        priority: Priority | None = None,
        status: KanbanStatus | None = None,
        gtd_status: GtdStatus | None = None,
        assignee: str | None = None,
        energy: EnergyLevel | None = None,
    ) -> WorkUpdateResponse:
        body = _build_body(
            id=id,
            title=title,
            content=content,
            priority=priority,
            status=status,
            gtd_status=gtd_status,
            assignee=assignee,
            energy=energy,
        )
        return WorkUpdateResponse.model_validate(self._request("update", body=body))

    def complete(
        self,
        *,
        id: str,
        notes: str | None = None,
    ) -> WorkCompleteResponse:
        body = _build_body(id=id, notes=notes)
        return WorkCompleteResponse.model_validate(self._request("complete", body=body))

    def delete(self, *, id: str) -> WorkDeleteResponse:
        body = _build_body(id=id)
        return WorkDeleteResponse.model_validate(self._request("delete", body=body))

    def task_handoff(
        self,
        *,
        id: str,
        to: str,
        notes: str | None = None,
    ) -> WorkTaskHandoffResponse:
        body = _build_body(id=id, to=to, notes=notes)
        return WorkTaskHandoffResponse.model_validate(self._request("task_handoff", body=body))

    def task_archive(
        self,
        *,
        before: str | None = None,
        status: str | None = None,
    ) -> WorkTaskArchiveResponse:
        body = _build_body(before=before, status=status)
        return WorkTaskArchiveResponse.model_validate(self._request("task_archive", body=body))

    def schedule_list(
        self,
        *,
        date: str | None = None,
        days: int | None = None,
        lambda_id: str | None = None,
    ) -> WorkScheduleListResponse:
        body = _build_body(date=date, days=days, lambda_id=lambda_id)
        return _validate(WorkScheduleListResponse, self._request("schedule_list", body=body), list_key="events")

    def schedule_add(
        self,
        *,
        title: str,
        start: str,
        end: str | None = None,
        kind: EventKind | None = None,
        notes: str | None = None,
        recurrence: str | None = None,
        lambda_id: str | None = None,
    ) -> WorkScheduleAddResponse:
        body = _build_body(
            title=title,
            start=start,
            end=end,
            kind=kind,
            notes=notes,
            recurrence=recurrence,
            lambda_id=lambda_id,
        )
        return WorkScheduleAddResponse.model_validate(self._request("schedule_add", body=body))

    def schedule_today(
        self,
        *,
        lambda_id: str | None = None,
    ) -> WorkScheduleTodayResponse:
        body = _build_body(lambda_id=lambda_id)
        return _validate(WorkScheduleTodayResponse, self._request("schedule_today", body=body), list_key="events")

    def schedule_delete(self, *, id: str) -> WorkScheduleDeleteResponse:
        body = _build_body(id=id)
        return WorkScheduleDeleteResponse.model_validate(
            self._request("schedule_delete", body=body)
        )

    def schedule_sync(
        self,
        *,
        source: str | None = None,
    ) -> WorkScheduleSyncResponse:
        body = _build_body(source=source)
        return WorkScheduleSyncResponse.model_validate(self._request("schedule_sync", body=body))

    def schedule_get(self, *, id: str) -> WorkScheduleGetResponse:
        body = _build_body(id=id)
        return WorkScheduleGetResponse.model_validate(self._request("schedule_get", body=body))

    def schedule_update(
        self,
        *,
        id: str,
        title: str | None = None,
        start: str | None = None,
        end: str | None = None,
        kind: EventKind | None = None,
        notes: str | None = None,
    ) -> WorkScheduleUpdateResponse:
        body = _build_body(
            id=id,
            title=title,
            start=start,
            end=end,
            kind=kind,
            notes=notes,
        )
        return WorkScheduleUpdateResponse.model_validate(
            self._request("schedule_update", body=body)
        )

    def areas(
        self,
        *,
        status: AreaStatus | None = None,
        limit: int | None = None,
    ) -> WorkAreasResponse:
        body = _build_body(status=status, limit=limit)
        return _validate(WorkAreasResponse, self._request("areas", body=body), list_key="areas")

    def area_get(self, *, id: str) -> WorkAreaGetResponse:
        body = _build_body(id=id)
        return WorkAreaGetResponse.model_validate(self._request("area_get", body=body))

    def area_create(
        self,
        *,
        name: str,
        description: str | None = None,
        status: AreaStatus | None = None,
    ) -> WorkAreaCreateResponse:
        body = _build_body(name=name, description=description, status=status)
        return WorkAreaCreateResponse.model_validate(self._request("area_create", body=body))

    def area_update(
        self,
        *,
        id: str,
        name: str | None = None,
        description: str | None = None,
        status: AreaStatus | None = None,
    ) -> WorkAreaUpdateResponse:
        body = _build_body(id=id, name=name, description=description, status=status)
        return WorkAreaUpdateResponse.model_validate(self._request("area_update", body=body))

    def project_create(
        self,
        *,
        area_id: str,
        name: str,
        description: str | None = None,
        status: ProjectStatus | None = None,
    ) -> WorkProjectCreateResponse:
        body = _build_body(
            area_id=area_id,
            name=name,
            description=description,
            status=status,
        )
        return WorkProjectCreateResponse.model_validate(self._request("project_create", body=body))

    def project_update(
        self,
        *,
        id: str,
        name: str | None = None,
        description: str | None = None,
        status: ProjectStatus | None = None,
    ) -> WorkProjectUpdateResponse:
        body = _build_body(id=id, name=name, description=description, status=status)
        return WorkProjectUpdateResponse.model_validate(self._request("project_update", body=body))

    def project_assign(
        self,
        *,
        project_id: str,
        task_id: str,
    ) -> WorkProjectAssignResponse:
        body = _build_body(project_id=project_id, task_id=task_id)
        return WorkProjectAssignResponse.model_validate(self._request("project_assign", body=body))

    def queue_decision(
        self,
        *,
        title: str,
        options: list[str],
        context: str | None = None,
        deadline: str | None = None,
    ) -> WorkQueueDecisionResponse:
        body = _build_body(
            title=title,
            options=options,
            context=context,
            deadline=deadline,
        )
        return WorkQueueDecisionResponse.model_validate(self._request("queue_decision", body=body))

    def decisions(
        self,
        *,
        status: str | None = None,
        limit: int | None = None,
    ) -> WorkDecisionsResponse:
        body = _build_body(status=status, limit=limit)
        return _validate(WorkDecisionsResponse, self._request("decisions", body=body), list_key="decisions")

    def decide(
        self,
        *,
        id: str,
        choice: str,
        rationale: str | None = None,
    ) -> WorkDecideResponse:
        body = _build_body(id=id, choice=choice, rationale=rationale)
        return WorkDecideResponse.model_validate(self._request("decide", body=body))


class AsyncWork(AsyncResource):
    _service = "work"

    async def list(self, **kwargs: Any) -> WorkListResponse:
        body = _build_body(**kwargs)
        return _validate(WorkListResponse, await self._request("list", body=body))

    async def next(self, **kwargs: Any) -> WorkNextResponse:
        body = _build_body(**kwargs)
        return _validate(WorkNextResponse, await self._request("next", body=body))

    async def assign(self, *, title: str, **kwargs: Any) -> WorkAssignResponse:
        body = _build_body(title=title, **kwargs)
        return WorkAssignResponse.model_validate(await self._request("assign", body=body))

    async def update(self, *, id: str, **kwargs: Any) -> WorkUpdateResponse:
        body = _build_body(id=id, **kwargs)
        return WorkUpdateResponse.model_validate(await self._request("update", body=body))

    async def complete(self, *, id: str, **kwargs: Any) -> WorkCompleteResponse:
        body = _build_body(id=id, **kwargs)
        return WorkCompleteResponse.model_validate(await self._request("complete", body=body))

    async def delete(self, *, id: str) -> WorkDeleteResponse:
        body = _build_body(id=id)
        return WorkDeleteResponse.model_validate(await self._request("delete", body=body))

    async def task_handoff(self, *, id: str, to: str, **kwargs: Any) -> WorkTaskHandoffResponse:
        body = _build_body(id=id, to=to, **kwargs)
        return WorkTaskHandoffResponse.model_validate(
            await self._request("task_handoff", body=body)
        )

    async def task_archive(self, **kwargs: Any) -> WorkTaskArchiveResponse:
        body = _build_body(**kwargs)
        return WorkTaskArchiveResponse.model_validate(
            await self._request("task_archive", body=body)
        )

    async def schedule_list(self, **kwargs: Any) -> WorkScheduleListResponse:
        body = _build_body(**kwargs)
        return _validate(
            WorkScheduleListResponse, await self._request("schedule_list", body=body), list_key="events"
        )

    async def schedule_add(
        self, *, title: str, start: str, **kwargs: Any
    ) -> WorkScheduleAddResponse:
        body = _build_body(title=title, start=start, **kwargs)
        return WorkScheduleAddResponse.model_validate(
            await self._request("schedule_add", body=body)
        )

    async def schedule_today(self, **kwargs: Any) -> WorkScheduleTodayResponse:
        body = _build_body(**kwargs)
        return _validate(
            WorkScheduleTodayResponse, await self._request("schedule_today", body=body), list_key="events"
        )

    async def schedule_delete(self, *, id: str) -> WorkScheduleDeleteResponse:
        body = _build_body(id=id)
        return WorkScheduleDeleteResponse.model_validate(
            await self._request("schedule_delete", body=body)
        )

    async def schedule_sync(self, **kwargs: Any) -> WorkScheduleSyncResponse:
        body = _build_body(**kwargs)
        return WorkScheduleSyncResponse.model_validate(
            await self._request("schedule_sync", body=body)
        )

    async def schedule_get(self, *, id: str) -> WorkScheduleGetResponse:
        body = _build_body(id=id)
        return WorkScheduleGetResponse.model_validate(
            await self._request("schedule_get", body=body)
        )

    async def schedule_update(self, *, id: str, **kwargs: Any) -> WorkScheduleUpdateResponse:
        body = _build_body(id=id, **kwargs)
        return WorkScheduleUpdateResponse.model_validate(
            await self._request("schedule_update", body=body)
        )

    async def areas(self, **kwargs: Any) -> WorkAreasResponse:
        body = _build_body(**kwargs)
        return _validate(WorkAreasResponse, await self._request("areas", body=body), list_key="areas")

    async def area_get(self, *, id: str) -> WorkAreaGetResponse:
        body = _build_body(id=id)
        return WorkAreaGetResponse.model_validate(await self._request("area_get", body=body))

    async def area_create(self, *, name: str, **kwargs: Any) -> WorkAreaCreateResponse:
        body = _build_body(name=name, **kwargs)
        return WorkAreaCreateResponse.model_validate(await self._request("area_create", body=body))

    async def area_update(self, *, id: str, **kwargs: Any) -> WorkAreaUpdateResponse:
        body = _build_body(id=id, **kwargs)
        return WorkAreaUpdateResponse.model_validate(await self._request("area_update", body=body))

    async def project_create(
        self, *, area_id: str, name: str, **kwargs: Any
    ) -> WorkProjectCreateResponse:
        body = _build_body(area_id=area_id, name=name, **kwargs)
        return WorkProjectCreateResponse.model_validate(
            await self._request("project_create", body=body)
        )

    async def project_update(self, *, id: str, **kwargs: Any) -> WorkProjectUpdateResponse:
        body = _build_body(id=id, **kwargs)
        return WorkProjectUpdateResponse.model_validate(
            await self._request("project_update", body=body)
        )

    async def project_assign(self, *, project_id: str, task_id: str) -> WorkProjectAssignResponse:
        body = _build_body(project_id=project_id, task_id=task_id)
        return WorkProjectAssignResponse.model_validate(
            await self._request("project_assign", body=body)
        )

    async def queue_decision(
        self, *, title: str, options: list[str], **kwargs: Any
    ) -> WorkQueueDecisionResponse:
        body = _build_body(title=title, options=options, **kwargs)
        return WorkQueueDecisionResponse.model_validate(
            await self._request("queue_decision", body=body)
        )

    async def decisions(self, **kwargs: Any) -> WorkDecisionsResponse:
        body = _build_body(**kwargs)
        return _validate(WorkDecisionsResponse, await self._request("decisions", body=body), list_key="decisions")

    async def decide(self, *, id: str, choice: str, **kwargs: Any) -> WorkDecideResponse:
        body = _build_body(id=id, choice=choice, **kwargs)
        return WorkDecideResponse.model_validate(await self._request("decide", body=body))
