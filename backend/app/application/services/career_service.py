"""Career & placement: resume analysis, readiness, mock interviews."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId

from app.application.services.placement_service import PlacementReadinessEngine
from app.application.services.twin_service import TwinService
from app.application.use_cases import NotFoundError
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.database.repositories.mongo_career_repository import MongoCareerRepository
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository
from app.schemas.career import (
    CompanyReadinessSchema,
    MockInterviewCompleteRequestSchema,
    MockInterviewFeedbackSchema,
    MockInterviewStartRequestSchema,
    MockInterviewStartResponseSchema,
    MockQuestionSchema,
    ReadinessBreakdownSchema,
    ReadinessDashboardSchema,
    ResumeAnalyzeRequestSchema,
    ResumeAnalyzeResponseSchema,
)

MOCK_QUESTION_BANK: list[dict[str, str]] = [
    {
        "question_id": "q1",
        "prompt": "Explain how you would detect a cycle in a directed graph.",
        "category": "technical",
    },
    {
        "question_id": "q2",
        "prompt": "Walk through the time complexity of inserting into a balanced BST.",
        "category": "technical",
    },
    {
        "question_id": "q3",
        "prompt": "Tell me about a time you debugged a difficult problem under deadline pressure.",
        "category": "behavioral",
    },
]


class CareerService:
    def __init__(
        self,
        career_repo: MongoCareerRepository,
        course_repo: MongoCourseRepository,
        twin_repo: MongoTwinRepository,
        orchestrator: AIOrchestrator,
        twin_service: TwinService | None = None,
    ) -> None:
        self._career = career_repo
        self._courses = course_repo
        self._twins = twin_repo
        self._orchestrator = orchestrator
        self._twin = twin_service
        self._engine = PlacementReadinessEngine()

    async def _resolve_course(self, course_code: str):
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")
        return course

    async def _load_twin_doc(self, user_id: str, course_id: ObjectId) -> dict[str, Any]:
        twin = await self._twins.ensure_twin(user_id, course_id)
        return twin

    async def analyze_resume(
        self,
        user_id: str,
        payload: ResumeAnalyzeRequestSchema,
    ) -> ResumeAnalyzeResponseSchema:
        await self._resolve_course(payload.course_code)

        raw = await self._orchestrator.analyze_resume(
            payload.resume_text,
            target_company=payload.target_company,
        )

        result = ResumeAnalyzeResponseSchema(
            ats_score=float(raw.get("ats_score", 0.72)),
            summary=raw.get("summary", ""),
            skill_gaps=list(raw.get("skill_gaps", [])),
            project_suggestions=list(raw.get("project_suggestions", [])),
            improvements=list(raw.get("improvements", [])),
        )

        await self._career.save_resume_analysis(
            {
                "user_id": ObjectId(user_id),
                "course_code": payload.course_code.upper(),
                "target_company": payload.target_company.lower(),
                "ats_score": result.ats_score,
                "summary": result.summary,
                "skill_gaps": result.skill_gaps,
            }
        )

        return result

    async def get_readiness_dashboard(
        self,
        user_id: str,
        course_code: str,
        company_key: str | None = None,
    ) -> ReadinessDashboardSchema | CompanyReadinessSchema:
        course = await self._resolve_course(course_code)
        twin = await self._load_twin_doc(user_id, ObjectId(course.id))
        dimensions = twin.get("dimensions", {})
        career_goal = str(dimensions.get("career_goal", "google_swe_intern"))

        resume_score = await self._career.get_latest_resume_score(user_id)
        templates = await self._career.list_templates()
        if company_key:
            templates = [t for t in templates if t.get("company_key") == company_key.lower()]
            if not templates:
                raise NotFoundError(f"Company template {company_key} not found")

        companies: list[CompanyReadinessSchema] = []
        for template in templates:
            mock_avg = await self._career.avg_mock_score(
                user_id, template.get("company_key")
            )
            signals = self._engine.compute_signals(
                twin,
                resume_score=resume_score,
                mock_score=mock_avg,
                focus_topics=list(template.get("focus_topics", [])),
            )
            percent, gaps, recommendations = self._engine.compute_readiness(
                signals, template.get("rubric", {})
            )
            companies.append(
                CompanyReadinessSchema(
                    company_key=template["company_key"],
                    display_name=template.get("display_name", template["company_key"]),
                    readiness_percent=percent,
                    breakdown=ReadinessBreakdownSchema(**signals),
                    gaps=gaps,
                    recommendations=recommendations,
                )
            )

        dashboard = ReadinessDashboardSchema(
            course_code=course_code.upper(),
            career_goal=career_goal,
            companies=companies,
        )

        await self._career.cache_readiness(
            user_id,
            course_code,
            [c.model_dump() for c in companies],
        )

        if company_key and companies:
            return companies[0]
        return dashboard

    async def start_mock_interview(
        self,
        user_id: str,
        payload: MockInterviewStartRequestSchema,
    ) -> MockInterviewStartResponseSchema:
        await self._resolve_course(payload.course_code)
        template = await self._career.get_template(payload.company_key)
        if not template:
            raise NotFoundError(f"Company template {payload.company_key} not found")

        raw_questions = await self._orchestrator.generate_mock_questions(
            company_key=payload.company_key,
            interview_type=payload.interview_type,
        )
        questions = [
            MockQuestionSchema(
                question_id=q.get("question_id", f"q{i + 1}"),
                prompt=q.get("prompt", ""),
                category=q.get("category", "mixed"),
            )
            for i, q in enumerate(raw_questions or MOCK_QUESTION_BANK)
        ]

        interview_id = await self._career.create_interview(
            {
                "user_id": ObjectId(user_id),
                "course_code": payload.course_code.upper(),
                "company_key": payload.company_key.lower(),
                "interview_type": payload.interview_type,
                "questions": [q.model_dump() for q in questions],
            }
        )

        return MockInterviewStartResponseSchema(
            interview_id=interview_id,
            company_key=payload.company_key.lower(),
            interview_type=payload.interview_type,
            status="in_progress",
            questions=questions,
        )

    async def complete_mock_interview(
        self,
        user_id: str,
        interview_id: str,
        payload: MockInterviewCompleteRequestSchema,
    ) -> MockInterviewFeedbackSchema:
        interview = await self._career.get_interview(interview_id)
        if not interview:
            raise NotFoundError("Interview not found")
        if str(interview.get("user_id")) != str(user_id):
            raise NotFoundError("Interview not found")
        if interview.get("status") == "completed":
            raise NotFoundError("Interview already completed")

        questions = interview.get("questions", [])
        raw = await self._orchestrator.score_mock_interview(
            company_key=interview.get("company_key", "google"),
            questions=questions,
            answers=[a.model_dump() for a in payload.answers],
        )

        feedback = MockInterviewFeedbackSchema(
            interview_id=interview_id,
            company_key=interview.get("company_key", "google"),
            overall_score=float(raw.get("overall_score", 0.7)),
            communication_score=float(raw.get("communication_score", 0.68)),
            technical_score=float(raw.get("technical_score", 0.72)),
            summary=raw.get("summary", ""),
            strengths=list(raw.get("strengths", [])),
            improvements=list(raw.get("improvements", [])),
            question_feedback=list(raw.get("question_feedback", [])),
        )

        await self._career.complete_interview(
            ObjectId(interview_id),
            {
                "answers": [a.model_dump() for a in payload.answers],
                "overall_score": feedback.overall_score,
                "communication_score": feedback.communication_score,
                "technical_score": feedback.technical_score,
                "feedback": feedback.model_dump(),
            },
        )

        course_code = interview.get("course_code", "CS301")
        course = await self._resolve_course(course_code)
        if self._twin:
            await self._twin.apply_interview_result(
                user_id,
                ObjectId(course.id),
                overall_score=feedback.overall_score,
                communication_score=feedback.communication_score,
            )

        return feedback

    async def get_mock_feedback(
        self,
        user_id: str,
        interview_id: str,
    ) -> MockInterviewFeedbackSchema:
        interview = await self._career.get_interview(interview_id)
        if not interview or str(interview.get("user_id")) != user_id:
            raise NotFoundError("Interview not found")
        if interview.get("status") != "completed":
            raise NotFoundError("Interview not completed yet")

        stored = interview.get("feedback")
        if stored:
            return MockInterviewFeedbackSchema(**stored)

        return MockInterviewFeedbackSchema(
            interview_id=interview_id,
            company_key=interview.get("company_key", "google"),
            overall_score=float(interview.get("overall_score", 0.0)),
            communication_score=float(interview.get("communication_score", 0.0)),
            technical_score=float(interview.get("technical_score", 0.0)),
            summary="Feedback recorded.",
            strengths=[],
            improvements=[],
            question_feedback=[],
        )
