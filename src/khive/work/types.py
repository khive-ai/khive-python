from __future__ import annotations


from pydantic import BaseModel, Field

from khive._types.enums import (
    Priority,
    GtdStatus,
    KanbanStatus,
    EnergyLevel,
    EventKind,
    AreaStatus,
    ProjectStatus,
)


class WorkItem(BaseModel):
    id: str
    title: str
    content: str | None = None
    priority: Priority | None = None
    status: KanbanStatus | None = None
    gtd_status: GtdStatus | None = None
    assignee: str | None = None
    energy: EnergyLevel | None = None
    area_id: str | None = None
    project_id: str | None = None
    created_at: str | int | None = None
    updated_at: str | int | None = None
    completed_at: str | int | None = None


class ScheduleEvent(BaseModel):
    id: str
    title: str
    start: str
    end: str | None = None
    kind: EventKind | None = None
    notes: str | None = None
    recurrence: str | None = None


class Area(BaseModel):
    id: str
    name: str
    description: str | None = None
    status: AreaStatus | None = None


class Project(BaseModel):
    id: str
    name: str
    area_id: str | None = None
    description: str | None = None
    status: ProjectStatus | None = None


class Decision(BaseModel):
    id: str
    title: str
    options: list[str] | None = None
    choice: str | None = None
    rationale: str | None = None
    status: str | None = None
    context: str | None = None
    deadline: str | None = None


class WorkListResponse(BaseModel):
    items: list[WorkItem] = Field(default_factory=list)
    total: int | None = None


class WorkNextResponse(BaseModel):
    items: list[WorkItem] = Field(default_factory=list)


class WorkAssignResponse(BaseModel):
    id: str
    status: str | None = None


class WorkUpdateResponse(BaseModel):
    id: str
    status: str | None = None


class WorkCompleteResponse(BaseModel):
    id: str
    status: str | None = None


class WorkDeleteResponse(BaseModel):
    id: str
    status: str | None = None


class WorkTaskHandoffResponse(BaseModel):
    id: str
    to: str
    status: str | None = None


class WorkTaskArchiveResponse(BaseModel):
    archived: int | None = None


class WorkScheduleListResponse(BaseModel):
    events: list[ScheduleEvent] = Field(default_factory=list)


class WorkScheduleAddResponse(BaseModel):
    id: str
    status: str | None = None


class WorkScheduleTodayResponse(BaseModel):
    events: list[ScheduleEvent] = Field(default_factory=list)


class WorkScheduleDeleteResponse(BaseModel):
    id: str
    status: str | None = None


class WorkScheduleSyncResponse(BaseModel):
    synced: int | None = None
    status: str | None = None


class WorkScheduleGetResponse(BaseModel):
    event: ScheduleEvent


class WorkScheduleUpdateResponse(BaseModel):
    id: str
    status: str | None = None


class WorkAreasResponse(BaseModel):
    areas: list[Area] = Field(default_factory=list)


class WorkAreaGetResponse(BaseModel):
    area: Area


class WorkAreaCreateResponse(BaseModel):
    id: str
    status: str | None = None


class WorkAreaUpdateResponse(BaseModel):
    id: str
    status: str | None = None


class WorkProjectCreateResponse(BaseModel):
    id: str
    status: str | None = None


class WorkProjectUpdateResponse(BaseModel):
    id: str
    status: str | None = None


class WorkProjectAssignResponse(BaseModel):
    project_id: str
    task_id: str
    status: str | None = None


class WorkQueueDecisionResponse(BaseModel):
    id: str
    status: str | None = None


class WorkDecisionsResponse(BaseModel):
    decisions: list[Decision] = Field(default_factory=list)


class WorkDecideResponse(BaseModel):
    id: str
    choice: str
    status: str | None = None
