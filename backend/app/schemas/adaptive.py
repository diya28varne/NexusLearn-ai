"""Adaptive learning API schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

ActivityType = Literal["lesson", "lab", "quiz", "revision", "project", "mock_interview"]
DeliveryMode = Literal["vr", "web", "either"]
Priority = Literal["critical", "recommended", "optional"]


class AdaptiveRecommendationSchema(BaseModel):
    activity_type: ActivityType
    resource_id: str
    title: str
    reason: str
    priority: Priority
    estimated_minutes: int = Field(ge=5, le=480)
    delivery_mode: DeliveryMode
    scene_id: str | None = None
    node_key: str


class AdaptiveNextResponseSchema(BaseModel):
    course_code: str
    learning_style: str
    primary: AdaptiveRecommendationSchema
    alternates: list[AdaptiveRecommendationSchema] = Field(default_factory=list)


class AdaptivePathNodeSchema(BaseModel):
    node_key: str
    title: str
    activity_type: ActivityType
    mastery: float
    status: Literal["locked", "available", "completed", "revision_due"]
    prerequisites: list[str] = Field(default_factory=list)


class AdaptivePathResponseSchema(BaseModel):
    course_code: str
    nodes: list[AdaptivePathNodeSchema]


class AdaptiveFeedbackRequestSchema(BaseModel):
    resource_id: str
    node_key: str
    accepted: bool
