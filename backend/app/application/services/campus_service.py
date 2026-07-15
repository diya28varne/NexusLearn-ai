"""Main Tower subject roadmap service."""

from __future__ import annotations

from typing import Any

from bson import ObjectId

from app.application.use_cases import NotFoundError
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository
from app.infrastructure.seed.subject_roadmaps import SUBJECT_ROADMAPS
from app.schemas.campus import MainTowerRoadmapsSchema, RoadmapStepSchema, SubjectRoadmapSchema

MASTERY_COMPLETE = 0.85
MASTERY_IN_PROGRESS = 0.55


class CampusService:
    def __init__(
        self,
        course_repo: MongoCourseRepository,
        twin_repo: MongoTwinRepository,
    ) -> None:
        self._courses = course_repo
        self._twins = twin_repo

    async def _resolve_course(self, course_code: str):
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")
        return course

    @staticmethod
    def _step_status(
        mastery: float,
        prev_completed: bool,
    ) -> tuple[str, bool]:
        if mastery >= MASTERY_COMPLETE:
            return "completed", True
        if mastery >= MASTERY_IN_PROGRESS:
            return "in_progress", False
        if prev_completed:
            return "available", False
        return "locked", False

    def _build_subject_roadmap(
        self,
        subject: dict[str, Any],
        topic_mastery: dict[str, Any],
    ) -> SubjectRoadmapSchema:
        steps_out: list[RoadmapStepSchema] = []
        prev_completed = True
        completed_count = 0
        recommended_next: str | None = None

        for step in subject["steps"]:
            tag = step["topic_tag"]
            mastery = float(topic_mastery.get(tag, {}).get("score", 0.35))
            status, is_completed = self._step_status(mastery, prev_completed)

            if status == "completed":
                completed_count += 1
            elif recommended_next is None and status in ("available", "in_progress"):
                recommended_next = step["title"]

            steps_out.append(
                RoadmapStepSchema(
                    step_key=step["step_key"],
                    title=step["title"],
                    estimated_hours=step["estimated_hours"],
                    topic_tag=tag,
                    status=status,
                    mastery=round(mastery, 3),
                )
            )
            prev_completed = is_completed or status == "completed"

        total = len(subject["steps"])
        progress = round((completed_count / total) * 100, 1) if total else 0.0

        return SubjectRoadmapSchema(
            subject_key=subject["subject_key"],
            display_name=subject["display_name"],
            description=subject["description"],
            color=subject["color"],
            progress_percent=progress,
            steps=steps_out,
            recommended_next=recommended_next or (steps_out[0].title if steps_out else None),
        )

    async def get_main_tower_roadmaps(
        self,
        user_id: str,
        course_code: str,
        subject_key: str | None = None,
    ) -> MainTowerRoadmapsSchema | SubjectRoadmapSchema:
        course = await self._resolve_course(course_code)
        twin = await self._twins.ensure_twin(user_id, ObjectId(course.id))
        topic_mastery = twin.get("topic_mastery", {})

        templates = SUBJECT_ROADMAPS
        if subject_key:
            templates = [s for s in templates if s["subject_key"] == subject_key.lower()]
            if not templates:
                raise NotFoundError(f"Subject roadmap {subject_key} not found")

        subjects = [
            self._build_subject_roadmap(subject, topic_mastery) for subject in templates
        ]

        if subject_key and subjects:
            return subjects[0]

        return MainTowerRoadmapsSchema(
            course_code=course_code.upper(),
            subjects=subjects,
        )
