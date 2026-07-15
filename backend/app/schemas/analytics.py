"""Analytics and progress API schemas."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AnalyticsOverviewSchema(BaseModel):
    students_online: int
    students_online_delta: int
    active_sessions: int
    labs_running: int
    ai_queries_today: int
    ai_avg_latency_seconds: float


class AIPerformancePointSchema(BaseModel):
    hour: str
    query_count: int
    avg_latency_ms: float


class AIPerformanceSchema(BaseModel):
    points: list[AIPerformancePointSchema] = Field(default_factory=list)


class SceneEngagementSchema(BaseModel):
    scene_id: str
    display_name: str
    current_occupancy: int
    max_capacity: int
    booking_status: str


class CourseAnalyticsSchema(BaseModel):
    course_code: str
    title: str
    active_sessions: int
    ai_queries_today: int
    scenes: list[SceneEngagementSchema] = Field(default_factory=list)


class WeakAreaSchema(BaseModel):
    topic: str
    mastery_level: float
    error_count: int
    recommended_revision: bool


class QuizSummarySchema(BaseModel):
    quiz_id: str
    score_percent: float
    taken_at: str


class ProgressRecommendationSchema(BaseModel):
    topic: str
    reason: str
    priority: str


class StudentProgressSchema(BaseModel):
    course_code: str
    weak_areas: list[WeakAreaSchema] = Field(default_factory=list)
    recent_quizzes: list[QuizSummarySchema] = Field(default_factory=list)
    recommendations: list[ProgressRecommendationSchema] = Field(default_factory=list)


class OnlineCountSchema(BaseModel):
    count: int
    cached_at: str
    source: str
