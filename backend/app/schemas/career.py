"""Career & placement API schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

InterviewMode = Literal["google", "amazon", "microsoft", "meta", "adobe", "behavioral", "technical"]
InterviewStatus = Literal["in_progress", "completed"]


class ResumeAnalyzeRequestSchema(BaseModel):
    resume_text: str = Field(min_length=50, max_length=50000)
    target_company: str = Field(default="google", max_length=64)
    course_code: str = "CS301"


class ResumeAnalyzeResponseSchema(BaseModel):
    ats_score: float = Field(ge=0, le=1)
    summary: str
    skill_gaps: list[str]
    project_suggestions: list[str]
    improvements: list[str]


class ReadinessBreakdownSchema(BaseModel):
    dsa: float
    projects: float
    resume: float
    communication: float
    core: float
    mock_interview: float


class CompanyReadinessSchema(BaseModel):
    company_key: str
    display_name: str
    readiness_percent: float
    breakdown: ReadinessBreakdownSchema
    gaps: list[str]
    recommendations: list[str]


class ReadinessDashboardSchema(BaseModel):
    course_code: str
    career_goal: str
    companies: list[CompanyReadinessSchema]


class MockInterviewStartRequestSchema(BaseModel):
    company_key: InterviewMode = "google"
    interview_type: Literal["technical", "behavioral", "mixed"] = "mixed"
    course_code: str = "CS301"


class MockQuestionSchema(BaseModel):
    question_id: str
    prompt: str
    category: str


class MockInterviewStartResponseSchema(BaseModel):
    interview_id: str
    company_key: str
    interview_type: str
    status: InterviewStatus
    questions: list[MockQuestionSchema]


class MockAnswerSchema(BaseModel):
    question_id: str
    answer_text: str = Field(min_length=1, max_length=8000)
    transcript: str | None = None


class MockInterviewCompleteRequestSchema(BaseModel):
    answers: list[MockAnswerSchema]


class MockInterviewFeedbackSchema(BaseModel):
    interview_id: str
    company_key: str
    overall_score: float = Field(ge=0, le=1)
    communication_score: float = Field(ge=0, le=1)
    technical_score: float = Field(ge=0, le=1)
    summary: str
    strengths: list[str]
    improvements: list[str]
    question_feedback: list[dict[str, str]]
