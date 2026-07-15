"""Coding playground: run, review, twin updates."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId

from app.application.services.twin_service import TwinService
from app.application.use_cases import NotFoundError
from app.core.config import Settings
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.code.sandbox import run_code
from app.infrastructure.database.repositories.mongo_code_repository import MongoCodeRepository
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.schemas.code import (
    CodeReviewRequestSchema,
    CodeReviewResponseSchema,
    CodeRunRequestSchema,
    CodeRunResponseSchema,
    CodeSubmissionSchema,
    CodeIssueSchema,
)

class CodePlaygroundService:
    def __init__(
        self,
        settings: Settings,
        code_repo: MongoCodeRepository,
        course_repo: MongoCourseRepository,
        orchestrator: AIOrchestrator,
        twin_service: TwinService | None = None,
    ) -> None:
        self._settings = settings
        self._code = code_repo
        self._courses = course_repo
        self._orchestrator = orchestrator
        self._twin = twin_service

    async def _resolve_course(self, course_code: str):
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")
        return course

    async def run(self, user_id: str, payload: CodeRunRequestSchema) -> CodeRunResponseSchema:
        await self._resolve_course(payload.course_code)

        result = await run_code(
            payload.language,
            payload.source_code,
            stdin=payload.stdin,
            timeout_seconds=self._settings.code_execution_timeout_seconds,
        )

        await self._code.save_submission(
            {
                "user_id": ObjectId(user_id),
                "course_code": payload.course_code.upper(),
                "language": payload.language,
                "source_code": payload.source_code[:5000],
                "stdin": payload.stdin[:1000],
                "stdout": result.stdout[:10000],
                "stderr": result.stderr[:10000],
                "exit_code": result.exit_code,
                "execution_ms": result.execution_ms,
                "submission_type": "run",
            }
        )

        if self._twin and result.exit_code == 0:
            course = await self._resolve_course(payload.course_code)
            await self._twin.apply_code_result(
                user_id,
                ObjectId(course.id),
                success=True,
                review_score=None,
            )

        return CodeRunResponseSchema(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.exit_code,
            execution_ms=result.execution_ms,
            language=payload.language,
        )

    async def review(self, user_id: str, payload: CodeReviewRequestSchema) -> CodeReviewResponseSchema:
        course = await self._resolve_course(payload.course_code)

        raw = await self._orchestrator.review_code(
            payload.source_code,
            language=payload.language,
            problem_description=payload.problem_description,
        )

        review = CodeReviewResponseSchema(
            score=float(raw.get("score", 0.7)),
            summary=raw.get("summary", ""),
            issues=[
                CodeIssueSchema(
                    severity=i.get("severity", "info"),
                    message=i.get("message", ""),
                    line=i.get("line"),
                )
                for i in raw.get("issues", [])
            ],
            hints=list(raw.get("hints", [])),
            complexity=raw.get("complexity", "unknown"),
            strengths=list(raw.get("strengths", [])),
        )

        await self._code.save_submission(
            {
                "user_id": ObjectId(user_id),
                "course_code": payload.course_code.upper(),
                "language": payload.language,
                "source_code": payload.source_code[:5000],
                "review_score": review.score,
                "review_summary": review.summary,
                "submission_type": "review",
            }
        )

        if self._twin:
            await self._twin.apply_code_result(
                user_id,
                ObjectId(course.id),
                success=review.score >= 0.6,
                review_score=review.score,
            )

        return review

    async def list_submissions(self, user_id: str) -> list[CodeSubmissionSchema]:
        docs = await self._code.list_for_user(user_id)
        return [
            CodeSubmissionSchema(
                id=str(doc["_id"]),
                language=doc.get("language", "python"),
                course_code=doc.get("course_code", ""),
                exit_code=doc.get("exit_code"),
                review_score=float(doc["review_score"]) if doc.get("review_score") is not None else None,
                created_at=doc.get("created_at", datetime.now(UTC)).isoformat(),
            )
            for doc in docs
        ]
