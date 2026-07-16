from __future__ import annotations

from pydantic import BaseModel, Field


class QuizQuestion(BaseModel):
    question: str
    options: list[str]
    correct: int
    explanation: str


class QuizGenerateRequest(BaseModel):
    subject: str = "Data Structures"
    topic: str = "General"
    questionCount: int = Field(default=5, ge=1, le=20)
    difficulty: str = "medium"


class QuizResponse(BaseModel):
    quizId: str
    subject: str
    topic: str
    questions: list[QuizQuestion]


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    subject: str = "Data Structures"
    history: list[ChatMessage] = Field(default_factory=list)
    studentName: str = "Student"
    weakTopics: list[str] = Field(default_factory=list)


class SessionNotesRequest(BaseModel):
    subject: str = "Data Structures"
    transcript: list[ChatMessage] = Field(default_factory=list)
    sessionSummary: str | None = None
