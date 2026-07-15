"""AI tutor use cases."""

from __future__ import annotations

import time
import uuid
from datetime import UTC, datetime
from typing import Any

from bson import ObjectId

from app.application.services.twin_service import TwinService
from app.application.use_cases import NotFoundError, ValidationError
from app.core.config import Settings
from app.domain.repositories import UserRepository
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.ai.rate_limiter import AIRateLimiter
from app.infrastructure.database.repositories.mongo_ai_repository import (
    MongoAILogRepository,
    MongoQuizRepository,
    MongoWeakAreaRepository,
)
from app.schemas.ai import (
    ChatRequestSchema,
    ChatResponseSchema,
    ExplainObjectRequestSchema,
    ExplainObjectResponseSchema,
    GenerateQuizRequestSchema,
    GenerateQuizResponseSchema,
    QuizQuestionSchema,
    RevisionRecommendationSchema,
    SubmitQuizRequestSchema,
    SubmitQuizResponseSchema,
    TutorContextSchema,
)


class AIUnavailableError(Exception):
    """Raised when rate limited or provider fails."""


class AITutorService:
    def __init__(
        self,
        settings: Settings,
        orchestrator: AIOrchestrator,
        user_repo: UserRepository,
        ai_log_repo: MongoAILogRepository,
        weak_area_repo: MongoWeakAreaRepository,
        quiz_repo: MongoQuizRepository,
        rate_limiter: AIRateLimiter,
        twin_service: TwinService | None = None,
        library_service: Any | None = None,
    ) -> None:
        self._settings = settings
        self._orchestrator = orchestrator
        self._users = user_repo
        self._logs = ai_log_repo
        self._weak_areas = weak_area_repo
        self._quizzes = quiz_repo
        self._rate_limiter = rate_limiter
        self._twin = twin_service
        self._library = library_service

    def _check_rate_limit(self, user_id: str) -> None:
        if not self._rate_limiter.allow(user_id):
            raise AIUnavailableError("AI rate limit exceeded. Please wait a moment.")

    async def chat(self, user_id: str, payload: ChatRequestSchema) -> ChatResponseSchema:
        self._check_rate_limit(user_id)
        user = await self._users.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")

        weak_topics = await self._weak_areas.list_topics(user_id, payload.context.course_code)
        rag_chunks: list[str] = []
        if self._library:
            rag_chunks = await self._library.retrieve_for_rag(
                payload.context.course_code,
                payload.message,
            )
        result = await self._orchestrator.chat(
            payload.message,
            student_name=user.display_name,
            weak_topics=weak_topics,
            context=payload.context.model_dump(),
            rag_chunks=rag_chunks,
        )

        await self._logs.log(
            {
                "user_id": ObjectId(user_id),
                "session_id": ObjectId(payload.session_id) if payload.session_id else None,
                "interaction_type": "chat",
                "input_text": payload.message,
                "output_text": result["reply"],
                "context": payload.context.model_dump(),
                "llm_provider": self._orchestrator.provider.provider_name,
                "llm_model": self._orchestrator.provider.model_name,
                "latency_ms": result["latency_ms"],
                "token_count": result.get("token_count", {}),
            }
        )

        return ChatResponseSchema(
            reply=result["reply"],
            suggested_actions=result.get("suggested_actions", []),
            personalization_notes=result.get("personalization_notes", []),
            latency_ms=result["latency_ms"],
        )

    async def speech(
        self,
        user_id: str,
        transcript: str,
        session_id: str | None,
        context: TutorContextSchema,
    ) -> dict[str, Any]:
        self._check_rate_limit(user_id)
        chat_payload = ChatRequestSchema(message=transcript, session_id=session_id, context=context)
        response = await self.chat(user_id, chat_payload)
        return {
            "transcript": transcript,
            "reply": response.reply,
            "suggested_actions": response.suggested_actions,
            "latency_ms": response.latency_ms,
        }

    async def explain_object(
        self,
        user_id: str,
        payload: ExplainObjectRequestSchema,
    ) -> ExplainObjectResponseSchema:
        self._check_rate_limit(user_id)
        user = await self._users.get_by_id(user_id)
        if not user:
            raise NotFoundError("User not found")

        weak_topics = await self._weak_areas.list_topics(user_id, "CS301")
        result = await self._orchestrator.explain_object(
            object_id=payload.object_id,
            scene_id=payload.scene_id,
            student_name=user.display_name,
            weak_topics=weak_topics,
        )

        await self._logs.log(
            {
                "user_id": ObjectId(user_id),
                "session_id": ObjectId(payload.session_id) if payload.session_id else None,
                "interaction_type": "object_explain",
                "input_text": payload.object_id,
                "output_text": result.get("explanation", ""),
                "context": payload.model_dump(),
                "llm_provider": self._orchestrator.provider.provider_name,
                "llm_model": self._orchestrator.provider.model_name,
                "latency_ms": result.get("latency_ms", 0),
                "token_count": {},
            }
        )

        return ExplainObjectResponseSchema(
            explanation=result.get("explanation", ""),
            animation_trigger=result.get("animation_trigger"),
            follow_up_questions=result.get("follow_up_questions", []),
        )

    async def generate_quiz(
        self,
        user_id: str,
        payload: GenerateQuizRequestSchema,
    ) -> GenerateQuizResponseSchema:
        self._check_rate_limit(user_id)
        weak_topics = await self._weak_areas.list_topics(user_id, payload.course_code)
        generated = await self._orchestrator.generate_quiz(
            course_code=payload.course_code,
            lesson_id=payload.lesson_id,
            question_count=payload.question_count,
            difficulty=payload.difficulty,
            weak_topics=weak_topics,
        )

        course_id = await self._quizzes.get_course_id(payload.course_code)
        quiz_doc = {
            "quiz_id": generated["quiz_id"],
            "user_id": ObjectId(user_id),
            "course_id": course_id,
            "course_code": payload.course_code.upper(),
            "lesson_id": payload.lesson_id,
            "questions": generated["questions"],
            "created_at": datetime.now(UTC),
        }
        await self._quizzes.save_generated_quiz(quiz_doc)

        questions = [
            QuizQuestionSchema(
                question_id=q["question_id"],
                prompt=q["prompt"],
                options=q["options"],
                topic_tag=q.get("topic_tag", "general"),
            )
            for q in generated["questions"]
        ]

        return GenerateQuizResponseSchema(quiz_id=generated["quiz_id"], questions=questions)

    async def submit_quiz(
        self,
        user_id: str,
        quiz_id: str,
        payload: SubmitQuizRequestSchema,
    ) -> SubmitQuizResponseSchema:
        quiz = await self._quizzes.get_quiz(quiz_id)
        if not quiz:
            raise NotFoundError("Quiz not found")
        if str(quiz.get("user_id")) != user_id and quiz.get("user_id") != ObjectId(user_id):
            raise ValidationError("Quiz does not belong to this user")

        answer_map = {a.question_id: a.selected for a in payload.answers}
        evaluated = []
        weak_topics: list[str] = []
        correct_count = 0

        for question in quiz["questions"]:
            qid = question["question_id"]
            selected = answer_map.get(qid, "")
            correct = question.get("correct_answer", "")
            is_correct = selected == correct
            if is_correct:
                correct_count += 1
            else:
                topic = question.get("topic_tag", "general")
                weak_topics.append(topic)
                if quiz.get("course_id"):
                    await self._weak_areas.upsert_weak_topic(
                        user_id=user_id,
                        course_id=quiz["course_id"],
                        topic=topic,
                    )

            evaluated.append(
                {
                    "question_id": qid,
                    "prompt": question["prompt"],
                    "student_answer": selected,
                    "correct_answer": correct,
                    "is_correct": is_correct,
                    "topic_tag": question.get("topic_tag", "general"),
                }
            )

        total = max(len(quiz["questions"]), 1)
        score = int((correct_count / total) * 100)

        await self._quizzes.save_result(
            {
                "user_id": ObjectId(user_id),
                "course_id": quiz.get("course_id"),
                "lesson_id": quiz.get("lesson_id"),
                "quiz_id": quiz_id,
                "questions": evaluated,
                "score": score,
                "score_percent": float(score),
                "total_questions": total,
                "weak_topics": list(dict.fromkeys(weak_topics)),
                "generated_by_ai": True,
                "taken_at": datetime.now(UTC),
            }
        )

        if self._twin and quiz.get("course_id"):
            await self._twin.apply_quiz_result(
                user_id=user_id,
                course_id=quiz["course_id"],
                evaluated=evaluated,
                score_percent=score,
            )

        recommendations = [
            RevisionRecommendationSchema(topic=topic, priority="high" if i == 0 else "medium")
            for i, topic in enumerate(dict.fromkeys(weak_topics))
        ]

        return SubmitQuizResponseSchema(
            score=score,
            weak_topics=list(dict.fromkeys(weak_topics)),
            revision_recommendations=recommendations,
        )
