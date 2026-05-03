from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from khive._types.enums import MemoryType


class MemoryItem(BaseModel):
    model_config = {"extra": "allow"}

    id: str = ""
    content: str = ""
    memory_type: MemoryType | None = None
    importance: float | None = None
    source: str | None = None
    tags: list[str] | None = None
    metadata: dict[str, Any] | None = None
    created_at: str | int | None = None
    updated_at: str | int | None = None
    score: float | None = None


class NoteTarget(BaseModel):
    kind: str
    id: str


class Note(BaseModel):
    id: str
    content: str
    targets: list[NoteTarget] | None = None
    salience: float | None = None
    created_at: str | int | None = None


class MemoryRecallResponse(BaseModel):
    items: list[MemoryItem] = Field(default_factory=list)


class MemoryRememberResponse(BaseModel):
    id: str
    status: str | None = None


class MemoryUpdateResponse(BaseModel):
    id: str
    status: str | None = None


class MemoryForgetResponse(BaseModel):
    id: str
    status: str | None = None


class MemoryForgetBatchResponse(BaseModel):
    deleted: int | None = None
    dry_run: bool | None = None
    ids: list[str] | None = None


class MemoryListResponse(BaseModel):
    items: list[MemoryItem] = Field(default_factory=list)
    total: int | None = None


class MemoryFeedbackResponse(BaseModel):
    updated: int | None = None


class MemoryStatsResponse(BaseModel):
    total: int | None = None
    by_type: dict[str, int] | None = None
    by_source: dict[str, int] | None = None


class NoteCreateResponse(BaseModel):
    id: str
    status: str | None = None


class NoteCorrectResponse(BaseModel):
    id: str
    status: str | None = None


class NoteChainResponse(BaseModel):
    notes: list[Note] = Field(default_factory=list)
