"""Domain entities for the Smart Virtual Classroom platform."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal


@dataclass
class AvatarConfig:
    skin_tone: str = "medium"
    outfit_id: str = "default_01"
    accessory_ids: list[str] = field(default_factory=list)


@dataclass
class UserPreferences:
    voice_enabled: bool = True
    preferred_llm_tone: Literal["formal", "friendly", "socratic"] = "friendly"
    subtitles: bool = True
    font_scale: float = 1.0


@dataclass
class User:
    id: str
    firebase_uid: str
    email: str
    display_name: str
    role: Literal["student", "instructor", "admin"]
    avatar_config: AvatarConfig
    preferences: UserPreferences
    enrolled_course_ids: list[str]
    enrolled_course_codes: list[str]
    created_at: datetime
    updated_at: datetime
    last_active_at: datetime


@dataclass
class Scene:
    scene_id: str
    display_name: str
    unity_scene_name: str
    max_capacity: int = 30


@dataclass
class SyllabusItem:
    week: int
    topic: str
    learning_objectives: list[str]


@dataclass
class Course:
    id: str
    code: str
    title: str
    description: str
    instructor_id: str | None
    scenes: list[Scene]
    syllabus: list[SyllabusItem]
    is_active: bool
    created_at: datetime


@dataclass
class Session:
    id: str
    session_token: str
    user_id: str
    course_id: str
    course_code: str
    scene_id: str
    unity_scene_name: str
    status: Literal["pending", "active", "completed", "abandoned"]
    started_at: datetime
    ended_at: datetime | None
    duration_seconds: int | None
    platform: Literal["quest", "pcvr", "desktop"]
    expires_at: datetime | None = None
