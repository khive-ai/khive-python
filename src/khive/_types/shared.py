from __future__ import annotations

from pydantic import BaseModel


class ErrorDetail(BaseModel):
    code: int
    message: str
    error_code: str | None = None


class PaginatedResponse(BaseModel):
    total: int | None = None
    limit: int | None = None
    offset: int | None = None
