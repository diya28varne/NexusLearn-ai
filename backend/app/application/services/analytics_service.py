"""Analytics aggregation for dashboard and student progress."""

from __future__ import annotations

from datetime import UTC, datetime

from bson import ObjectId

from app.application.services.twin_service import TwinService
from app.application.use_cases import GetSceneDetail, NotFoundError
from app.infrastructure.database.repositories.mongo_ai_repository import MongoAILogRepository
from app.infrastructure.database.repositories.mongo_analytics_repository import MongoAnalyticsRepository
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_session_repository import MongoSessionRepository
from app.schemas.analytics import (
    AIPerformancePointSchema,
    AIPerformanceSchema,
    AnalyticsOverviewSchema,
    CourseAnalyticsSchema,
    ProgressRecommendationSchema,
    QuizSummarySchema,
    SceneEngagementSchema,
    StudentProgressSchema,
    WeakAreaSchema,
)


class AnalyticsService:
    def __init__(
        self,
        analytics_repo: MongoAnalyticsRepository,
        session_repo: MongoSessionRepository,
        ai_log_repo: MongoAILogRepository,
        course_repo: MongoCourseRepository,
        get_scene: GetSceneDetail,
        twin_service: TwinService | None = None,
    ) -> None:
        self._analytics = analytics_repo
        self._sessions = session_repo
        self._ai_logs = ai_log_repo
        self._courses = course_repo
        self._get_scene = get_scene
        self._twin = twin_service

    async def get_overview(self) -> AnalyticsOverviewSchema:
        students_online = await self._analytics.count_students_online()
        yesterday_peak = await self._analytics.get_yesterday_online_peak()
        delta = students_online - yesterday_peak if yesterday_peak else max(students_online // 10, 0)

        active_sessions = await self._sessions.count_active()
        labs_running = await self._sessions.count_active_labs()
        ai_queries = await self._ai_logs.count_today()
        avg_ms = await self._ai_logs.avg_latency_today_ms()

        return AnalyticsOverviewSchema(
            students_online=students_online,
            students_online_delta=delta,
            active_sessions=active_sessions,
            labs_running=labs_running,
            ai_queries_today=ai_queries,
            ai_avg_latency_seconds=round(avg_ms / 1000.0, 2),
        )

    async def get_ai_performance(self, hours: int = 24) -> AIPerformanceSchema:
        rows = await self._analytics.ai_performance_series(hours=hours)
        points = [
            AIPerformancePointSchema(
                hour=row["_id"],
                query_count=int(row.get("query_count", 0)),
                avg_latency_ms=round(float(row.get("avg_latency_ms") or 0), 1),
            )
            for row in rows
        ]
        return AIPerformanceSchema(points=points)

    async def get_course_analytics(self, course_code: str) -> CourseAnalyticsSchema:
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")

        active_sessions = await self._analytics.count_active_sessions_for_course(ObjectId(course.id))
        ai_queries = await self._analytics.ai_queries_for_course_today(course.code)

        scenes: list[SceneEngagementSchema] = []
        for scene in course.scenes:
            try:
                detail = await self._get_scene.execute(course.code, scene.scene_id)
            except NotFoundError:
                continue
            scenes.append(
                SceneEngagementSchema(
                    scene_id=detail.scene_id,
                    display_name=detail.display_name,
                    current_occupancy=detail.current_occupancy,
                    max_capacity=detail.max_capacity,
                    booking_status=detail.booking_status,
                )
            )

        return CourseAnalyticsSchema(
            course_code=course.code,
            title=course.title,
            active_sessions=active_sessions,
            ai_queries_today=ai_queries,
            scenes=scenes,
        )

    async def get_student_progress(self, user_id: str, course_code: str) -> StudentProgressSchema:
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")

        weak_docs = await self._analytics.list_weak_areas_for_user(user_id, ObjectId(course.id))

        if self._twin:
            twin = await self._twin.get_twin(user_id, course.code)
            if twin.topic_mastery:
                weak_areas = [
                    WeakAreaSchema(
                        topic=topic,
                        mastery_level=data.score,
                        error_count=data.error_count,
                        recommended_revision=data.score < 0.5,
                    )
                    for topic, data in twin.topic_mastery.items()
                ]
            else:
                weak_areas = self._weak_areas_from_docs(weak_docs)
        else:
            weak_areas = self._weak_areas_from_docs(weak_docs)

        quiz_docs = await self._analytics.list_recent_quiz_results(user_id)
        recent_quizzes = [
            QuizSummarySchema(
                quiz_id=str(doc.get("quiz_id", "")),
                score_percent=float(doc.get("score_percent", doc.get("score", 0))),
                taken_at=doc.get("taken_at", datetime.now(UTC)).isoformat(),
            )
            for doc in quiz_docs
        ]

        recommendations = [
            ProgressRecommendationSchema(
                topic=area.topic,
                reason=f"Mastery at {int(area.mastery_level * 100)}% — review recommended",
                priority="high" if area.mastery_level < 0.4 else "medium",
            )
            for area in weak_areas
            if area.recommended_revision
        ][:5]

        return StudentProgressSchema(
            course_code=course.code,
            weak_areas=weak_areas,
            recent_quizzes=recent_quizzes,
            recommendations=recommendations,
        )

    @staticmethod
    def _weak_areas_from_docs(docs: list) -> list[WeakAreaSchema]:
        return [
            WeakAreaSchema(
                topic=doc.get("topic", ""),
                mastery_level=float(doc.get("mastery_level", 0.5)),
                error_count=int(doc.get("error_count", 0)),
                recommended_revision=bool(doc.get("recommended_revision", False)),
            )
            for doc in docs
        ]
