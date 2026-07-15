"""Coding playground API schemas."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

CodeLanguage = Literal["python", "javascript"]


class CodeRunRequestSchema(BaseModel):
    language: CodeLanguage
    source_code: str = Field(min_length=1, max_length=50000)
    stdin: str = Field(default="", max_length=10000)
    course_code: str = "CS301"


class CodeRunResponseSchema(BaseModel):
    stdout: str
    stderr: str
    exit_code: int
    execution_ms: int
    language: CodeLanguage


class CodeIssueSchema(BaseModel):
    severity: Literal["error", "warning", "info"]
    message: str
    line: int | None = None


class CodeReviewRequestSchema(BaseModel):
    language: CodeLanguage
    source_code: str = Field(min_length=1, max_length=50000)
    course_code: str = "CS301"
    problem_description: str = Field(default="", max_length=2000)


class CodeReviewResponseSchema(BaseModel):
    score: float = Field(ge=0, le=1)
    summary: str
    issues: list[CodeIssueSchema]
    hints: list[str]
    complexity: str
    strengths: list[str]


class CodeSubmissionSchema(BaseModel):
    id: str
    language: CodeLanguage
    course_code: str
    exit_code: int | None
    review_score: float | None
    created_at: str
