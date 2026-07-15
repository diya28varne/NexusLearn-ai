"""Main Tower campus / subject roadmap schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class RoadmapStepSchema(BaseModel):
    step_key: str
    title: str
    estimated_hours: int
    topic_tag: str
    status: str = Field(description="locked | available | in_progress | completed")
    mastery: float = Field(ge=0, le=1, default=0.0)


class SubjectRoadmapSchema(BaseModel):
    subject_key: str
    display_name: str
    description: str
    color: str
    progress_percent: float = Field(ge=0, le=100)
    steps: list[RoadmapStepSchema]
    recommended_next: str | None = None


class MainTowerRoadmapsSchema(BaseModel):
    course_code: str
    hub_scene: str = "main_tower"
    subjects: list[SubjectRoadmapSchema]
