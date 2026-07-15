"""Media asset schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class MediaAssetSchema(BaseModel):
    id: str
    course_code: str
    lesson_id: str
    type: Literal["pdf", "slide", "video"]
    title: str
    storage_url: str
    thumbnail_url: str | None = None
    page_count: int | None = None
    duration_seconds: int | None = None


class MediaListSchema(BaseModel):
    items: list[MediaAssetSchema] = Field(default_factory=list)
