from __future__ import annotations

from pydantic import BaseModel, Field


class EnrolledSubject(BaseModel):
    subjectId: str
    enrolledAt: str


class Student(BaseModel):
    id: str
    firebaseUid: str
    name: str
    email: str
    avatarUrl: str | None = None
    enrolledSubjects: list[EnrolledSubject] = Field(default_factory=list)


class AuthVerifyRequest(BaseModel):
    idToken: str | None = None


class AuthLoginRequest(BaseModel):
    email: str
    password: str


class AuthVerifyResponse(BaseModel):
    valid: bool
    student: Student
    token: str


class SkillScores(BaseModel):
    dsa: float = 0.0
    algorithms: float = 0.0
    oop: float = 0.0
    networks: float = 0.0
    os: float = 0.0
    dbms: float = 0.0


class DailyActivity(BaseModel):
    date: str
    minutesStudied: int = 0
    questionsAsked: int = 0


class QuizHistoryItem(BaseModel):
    id: str
    subject: str
    topic: str
    score: float
    totalQuestions: int
    timeTaken: int
    takenAt: str
    trend: str = "same"


class Recommendation(BaseModel):
    topic: str
    mastery: float
    subject: str


class StudentAnalytics(BaseModel):
    skillScores: SkillScores
    classAverage: SkillScores | None = None
    weeklyActivity: list[DailyActivity] = Field(default_factory=list)
    quizHistory: list[QuizHistoryItem] = Field(default_factory=list)
    recommendations: list[Recommendation] = Field(default_factory=list)
    aiTimeline: list[dict] = Field(default_factory=list)
    topicDifficulty: list[dict] = Field(default_factory=list)
    focusScore: float = 0.0


class ActivityLogRequest(BaseModel):
    studentId: str
    subject: str | None = None
    minutesStudied: int = 0
    questionsAsked: int = 0
