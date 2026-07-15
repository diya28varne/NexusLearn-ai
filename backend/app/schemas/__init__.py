"""Pydantic schemas for API request/response contracts."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field


class AvatarConfigSchema(BaseModel):
    skin_tone: str = "medium"
    outfit_id: str = "default_01"
    accessory_ids: list[str] = Field(default_factory=list)


class AccessibilitySchema(BaseModel):
    subtitles: bool = True
    font_scale: float = 1.0


class UserPreferencesSchema(BaseModel):
    voice_enabled: bool = True
    preferred_llm_tone: Literal["formal", "friendly", "socratic"] = "friendly"
    accessibility: AccessibilitySchema = Field(default_factory=AccessibilitySchema)


class UserUpdateSchema(BaseModel):
    display_name: str | None = None
    avatar_config: AvatarConfigSchema | None = None
    preferences: UserPreferencesSchema | None = None


class UserResponse(BaseModel):
    id: str
    display_name: str
    email: EmailStr | str
    role: Literal["student", "instructor", "admin"]
    avatar_config: AvatarConfigSchema
    preferences: UserPreferencesSchema
    enrolled_courses: list[str]


class SceneSchema(BaseModel):
    scene_id: str
    display_name: str
    unity_scene_name: str
    max_capacity: int = 30


class SyllabusItemSchema(BaseModel):
    week: int
    topic: str
    learning_objectives: list[str] = Field(default_factory=list)


class CourseSummarySchema(BaseModel):
    code: str
    title: str
    description: str
    scene_count: int


class CourseDetailSchema(BaseModel):
    code: str
    title: str
    description: str
    scenes: list[SceneSchema]
    syllabus: list[SyllabusItemSchema]
    is_active: bool


class SceneDetailSchema(BaseModel):
    scene_id: str
    display_name: str
    unity_scene_name: str
    booking_status: Literal["open", "full", "closed"]
    current_occupancy: int
    max_capacity: int


class CreateSessionSchema(BaseModel):
    course_code: str
    scene_id: str
    platform: Literal["quest", "pcvr", "desktop"] = "desktop"
    unity_version: str | None = None


class SessionResponseSchema(BaseModel):
    session_id: str
    session_token: str
    unity_scene_name: str
    expires_at: datetime


class SessionDetailSchema(BaseModel):
    id: str
    course_code: str
    scene_id: str
    status: Literal["pending", "active", "completed", "abandoned"]
    started_at: datetime
    ended_at: datetime | None = None
    duration_seconds: int | None = None
    platform: Literal["quest", "pcvr", "desktop"]


class ActiveSessionsSchema(BaseModel):
    total_active: int
    labs_running: int
    by_scene: dict[str, int]


class ApiResponse(BaseModel):
    success: bool = True
    data: Any = None
    error: str | None = None
    meta: dict[str, Any] = Field(default_factory=dict)
