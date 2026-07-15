"""Digital Twin API schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

LearningStyle = Literal["visual", "auditory", "practical", "reading", "kinesthetic"]


class TwinDimensionsSchema(BaseModel):
    learning_speed: float = Field(ge=0, le=1, default=0.5)
    focus_level: float = Field(ge=0, le=1, default=0.5)
    memory_retention: float = Field(ge=0, le=1, default=0.5)
    confidence_level: float = Field(ge=0, le=1, default=0.5)
    attendance_rate: float = Field(ge=0, le=1, default=0.5)
    coding_ability: float = Field(ge=0, le=1, default=0.5)
    communication_skills: float = Field(ge=0, le=1, default=0.5)
    interview_readiness: float = Field(ge=0, le=1, default=0.5)
    career_goal: str = ""
    learning_style: LearningStyle = "visual"


class TopicMasterySchema(BaseModel):
    score: float = Field(ge=0, le=1)
    last_seen: str
    error_count: int = 0


class InferredSignalsSchema(BaseModel):
    prefers_voice: bool = False
    avg_session_minutes: float = 0.0
    peak_focus_hour_utc: int = 12


class DigitalTwinSchema(BaseModel):
    user_id: str
    course_code: str
    version: int = 1
    updated_at: str
    knowledge_score: float = Field(ge=0, le=1, description="Aggregate topic mastery")
    dimensions: TwinDimensionsSchema
    topic_mastery: dict[str, TopicMasterySchema]
    weak_topics: list[str]
    strong_topics: list[str]
    inferred_signals: InferredSignalsSchema


class TwinSnapshotSchema(BaseModel):
    date: str
    knowledge_score: float
    dimensions: TwinDimensionsSchema


class TwinHistorySchema(BaseModel):
    course_code: str
    snapshots: list[TwinSnapshotSchema]


class TwinTopicsSchema(BaseModel):
    course_code: str
    topic_mastery: dict[str, TopicMasterySchema]
    weak_topics: list[str]
    strong_topics: list[str]


class SetCareerGoalRequestSchema(BaseModel):
    career_goal: str = Field(min_length=1, max_length=128)
