"""AI tutor and quiz API schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


class TutorContextSchema(BaseModel):
    course_code: str = "CS301"
    scene_id: str | None = None
    lesson_id: str | None = None
    object_id: str | None = None


class ChatRequestSchema(BaseModel):
    message: str
    session_id: str | None = None
    context: TutorContextSchema = Field(default_factory=TutorContextSchema)


class ChatResponseSchema(BaseModel):
    reply: str
    suggested_actions: list[str] = Field(default_factory=list)
    personalization_notes: list[str] = Field(default_factory=list)
    latency_ms: int = 0


class SpeechResponseSchema(BaseModel):
    transcript: str
    reply: str
    suggested_actions: list[str] = Field(default_factory=list)
    latency_ms: int = 0


class ExplainObjectRequestSchema(BaseModel):
    object_id: str
    scene_id: str
    session_id: str | None = None


class ExplainObjectResponseSchema(BaseModel):
    explanation: str
    animation_trigger: str | None = None
    follow_up_questions: list[str] = Field(default_factory=list)


class GenerateQuizRequestSchema(BaseModel):
    course_code: str
    lesson_id: str
    question_count: int = Field(default=5, ge=1, le=10)
    difficulty: Literal["easy", "medium", "hard"] = "medium"


class QuizQuestionSchema(BaseModel):
    question_id: str
    prompt: str
    options: list[str]
    topic_tag: str
    correct_answer: str | None = None


class GenerateQuizResponseSchema(BaseModel):
    quiz_id: str
    questions: list[QuizQuestionSchema]


class QuizAnswerSchema(BaseModel):
    question_id: str
    selected: str


class SubmitQuizRequestSchema(BaseModel):
    answers: list[QuizAnswerSchema]


class RevisionRecommendationSchema(BaseModel):
    topic: str
    priority: Literal["low", "medium", "high"]


class SubmitQuizResponseSchema(BaseModel):
    score: int
    weak_topics: list[str]
    revision_recommendations: list[RevisionRecommendationSchema]
