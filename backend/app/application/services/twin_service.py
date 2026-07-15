"""Digital Twin business logic and event-driven updates."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId

from app.application.use_cases import NotFoundError
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository
from app.schemas.twin import (
    DigitalTwinSchema,
    InferredSignalsSchema,
    SetCareerGoalRequestSchema,
    TopicMasterySchema,
    TwinDimensionsSchema,
    TwinHistorySchema,
    TwinSnapshotSchema,
    TwinTopicsSchema,
)

MASTERY_CORRECT_DELTA = 0.05
MASTERY_WRONG_DELTA = -0.03
WEAK_TOPIC_THRESHOLD = 0.5
STRONG_TOPIC_THRESHOLD = 0.8
CONFIDENCE_HINT_DELTA = -0.02
CODING_RUN_SUCCESS_DELTA = 0.03
INTERVIEW_COMM_DELTA = 0.06
INTERVIEW_READINESS_DELTA = 0.05


class TwinService:
    def __init__(
        self,
        twin_repo: MongoTwinRepository,
        course_repo: MongoCourseRepository,
    ) -> None:
        self._twins = twin_repo
        self._courses = course_repo

    async def _resolve_course(self, course_code: str):
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")
        return course

    @staticmethod
    def _compute_knowledge_score(topic_mastery: dict[str, Any]) -> float:
        if not topic_mastery:
            return 0.5
        scores = [float(v.get("score", 0.5)) for v in topic_mastery.values()]
        return round(sum(scores) / len(scores), 3)

    @staticmethod
    def _classify_topics(topic_mastery: dict[str, Any]) -> tuple[list[str], list[str]]:
        weak = [t for t, v in topic_mastery.items() if float(v.get("score", 0.5)) < WEAK_TOPIC_THRESHOLD]
        strong = [t for t, v in topic_mastery.items() if float(v.get("score", 0.5)) >= STRONG_TOPIC_THRESHOLD]
        return weak, strong

    def _to_schema(
        self,
        twin: dict[str, Any],
        course_code: str,
        user_id: str,
    ) -> DigitalTwinSchema:
        topic_mastery_raw = twin.get("topic_mastery", {})
        topic_mastery = {
            topic: TopicMasterySchema(
                score=float(data.get("score", 0.5)),
                last_seen=self._iso(data.get("last_seen")),
                error_count=int(data.get("error_count", 0)),
            )
            for topic, data in topic_mastery_raw.items()
        }
        weak, strong = self._classify_topics(topic_mastery_raw)
        dims = twin.get("dimensions", {})
        signals = twin.get("inferred_signals", {})

        return DigitalTwinSchema(
            user_id=user_id,
            course_code=course_code,
            version=int(twin.get("version", 1)),
            updated_at=self._iso(twin.get("updated_at")),
            knowledge_score=self._compute_knowledge_score(topic_mastery_raw),
            dimensions=TwinDimensionsSchema(**dims),
            topic_mastery=topic_mastery,
            weak_topics=weak,
            strong_topics=strong,
            inferred_signals=InferredSignalsSchema(**signals),
        )

    @staticmethod
    def _iso(value: Any) -> str:
        if isinstance(value, datetime):
            return value.isoformat()
        if value is None:
            return datetime.now(UTC).isoformat()
        return str(value)

    async def get_twin(self, user_id: str, course_code: str) -> DigitalTwinSchema:
        course = await self._resolve_course(course_code)
        twin = await self._twins.ensure_twin(user_id, ObjectId(course.id))
        return self._to_schema(twin, course.code, user_id)

    async def get_history(self, user_id: str, course_code: str, days: int = 30) -> TwinHistorySchema:
        course = await self._resolve_course(course_code)
        await self._twins.ensure_twin(user_id, ObjectId(course.id))
        docs = await self._twins.list_snapshots(user_id, ObjectId(course.id), days=days)
        snapshots = [
            TwinSnapshotSchema(
                date=doc.get("date", ""),
                knowledge_score=float(doc.get("knowledge_score", 0.5)),
                dimensions=TwinDimensionsSchema(**doc.get("dimensions", {})),
            )
            for doc in reversed(docs)
        ]
        return TwinHistorySchema(course_code=course.code, snapshots=snapshots)

    async def get_topics(self, user_id: str, course_code: str) -> TwinTopicsSchema:
        twin_schema = await self.get_twin(user_id, course_code)
        return TwinTopicsSchema(
            course_code=twin_schema.course_code,
            topic_mastery=twin_schema.topic_mastery,
            weak_topics=twin_schema.weak_topics,
            strong_topics=twin_schema.strong_topics,
        )

    async def set_career_goal(
        self,
        user_id: str,
        course_code: str,
        payload: SetCareerGoalRequestSchema,
    ) -> DigitalTwinSchema:
        course = await self._resolve_course(course_code)
        twin = await self._twins.ensure_twin(user_id, ObjectId(course.id))
        twin.setdefault("dimensions", {})["career_goal"] = payload.career_goal
        await self._twins.save_twin(twin)
        await self._twins.append_event(
            user_id=user_id,
            course_id=ObjectId(course.id),
            event_type="CareerGoalSet",
            payload={"career_goal": payload.career_goal},
        )
        return self._to_schema(twin, course.code, user_id)

    async def apply_quiz_result(
        self,
        user_id: str,
        course_id: ObjectId,
        evaluated: list[dict[str, Any]],
        score_percent: int,
    ) -> None:
        twin = await self._twins.ensure_twin(user_id, course_id)
        topic_mastery: dict[str, Any] = dict(twin.get("topic_mastery", {}))
        dimensions: dict[str, Any] = dict(twin.get("dimensions", {}))
        now = datetime.now(UTC)

        for item in evaluated:
            topic = item.get("topic_tag", "general")
            entry = topic_mastery.get(topic, {"score": 0.5, "error_count": 0, "last_seen": now})
            current = float(entry.get("score", 0.5))

            if item.get("is_correct"):
                entry["score"] = min(1.0, round(current + MASTERY_CORRECT_DELTA, 3))
            else:
                entry["score"] = max(0.0, round(current + MASTERY_WRONG_DELTA, 3))
                entry["error_count"] = int(entry.get("error_count", 0)) + 1
                dimensions["confidence_level"] = max(
                    0.0,
                    round(float(dimensions.get("confidence_level", 0.5)) + CONFIDENCE_HINT_DELTA, 3),
                )

            entry["last_seen"] = now
            topic_mastery[topic] = entry

        dimensions["memory_retention"] = max(
            0.0,
            min(1.0, round(float(dimensions.get("memory_retention", 0.5)) + (score_percent - 50) / 500, 3)),
        )
        dimensions["learning_speed"] = max(
            0.0,
            min(1.0, round(float(dimensions.get("learning_speed", 0.5)) + score_percent / 1000, 3)),
        )

        twin["topic_mastery"] = topic_mastery
        twin["dimensions"] = dimensions
        await self._twins.save_twin(twin)

        knowledge_score = self._compute_knowledge_score(topic_mastery)
        await self._twins.append_snapshot(
            user_id=user_id,
            course_id=course_id,
            knowledge_score=knowledge_score,
            dimensions=dimensions,
        )
        await self._twins.append_event(
            user_id=user_id,
            course_id=course_id,
            event_type="QuizSubmitted",
            payload={"score_percent": score_percent, "question_count": len(evaluated)},
            delta={"knowledge_score": knowledge_score},
        )

    async def import_from_weak_areas(
        self,
        user_id: str,
        course_id: ObjectId,
        weak_area_docs: list[dict[str, Any]],
    ) -> None:
        twin = await self._twins.ensure_twin(user_id, course_id)
        topic_mastery: dict[str, Any] = dict(twin.get("topic_mastery", {}))
        now = datetime.now(UTC)

        for doc in weak_area_docs:
            topic = doc.get("topic", "")
            if not topic:
                continue
            topic_mastery[topic] = {
                "score": float(doc.get("mastery_level", 0.5)),
                "error_count": int(doc.get("error_count", 0)),
                "last_seen": doc.get("last_error_at", now),
            }

        twin["topic_mastery"] = topic_mastery
        await self._twins.save_twin(twin)

        knowledge_score = self._compute_knowledge_score(topic_mastery)
        await self._twins.append_snapshot(
            user_id=user_id,
            course_id=course_id,
            knowledge_score=knowledge_score,
            dimensions=twin.get("dimensions", {}),
        )

    async def apply_code_result(
        self,
        user_id: str,
        course_id: ObjectId,
        *,
        success: bool,
        review_score: float | None,
    ) -> None:
        twin = await self._twins.ensure_twin(user_id, course_id)
        dimensions: dict[str, Any] = dict(twin.get("dimensions", {}))
        current = float(dimensions.get("coding_ability", 0.5))

        if review_score is not None:
            delta = (review_score - 0.5) * 0.08
            dimensions["coding_ability"] = max(0.0, min(1.0, round(current + delta, 3)))
        elif success:
            dimensions["coding_ability"] = max(0.0, min(1.0, round(current + CODING_RUN_SUCCESS_DELTA, 3)))

        twin["dimensions"] = dimensions
        await self._twins.save_twin(twin)
        await self._twins.append_event(
            user_id=user_id,
            course_id=course_id,
            event_type="CodeSubmitted",
            payload={"success": success, "review_score": review_score},
            delta={"coding_ability": dimensions["coding_ability"]},
        )

    async def apply_interview_result(
        self,
        user_id: str,
        course_id: ObjectId,
        *,
        overall_score: float,
        communication_score: float,
    ) -> None:
        twin = await self._twins.ensure_twin(user_id, course_id)
        dimensions: dict[str, Any] = dict(twin.get("dimensions", {}))

        comm_current = float(dimensions.get("communication_skills", 0.5))
        readiness_current = float(dimensions.get("interview_readiness", 0.5))

        comm_delta = (communication_score - 0.5) * INTERVIEW_COMM_DELTA
        readiness_delta = (overall_score - 0.5) * INTERVIEW_READINESS_DELTA

        dimensions["communication_skills"] = max(
            0.0, min(1.0, round(comm_current + comm_delta, 3))
        )
        dimensions["interview_readiness"] = max(
            0.0, min(1.0, round(readiness_current + readiness_delta, 3))
        )

        twin["dimensions"] = dimensions
        await self._twins.save_twin(twin)
        await self._twins.append_event(
            user_id=user_id,
            course_id=course_id,
            event_type="MockInterviewCompleted",
            payload={
                "overall_score": overall_score,
                "communication_score": communication_score,
            },
            delta={
                "communication_skills": dimensions["communication_skills"],
                "interview_readiness": dimensions["interview_readiness"],
            },
        )
