"""Application use cases."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId

from app.core.config import Settings
from app.core.security import create_session_token
from app.domain.entities import Course, Session, User
from app.domain.repositories import CourseRepository, SessionRepository, UserRepository
from app.schemas import (
    AccessibilitySchema,
    ActiveSessionsSchema,
    AvatarConfigSchema,
    CourseDetailSchema,
    CourseSummarySchema,
    SceneDetailSchema,
    SceneSchema,
    SessionDetailSchema,
    SessionResponseSchema,
    SyllabusItemSchema,
    UserPreferencesSchema,
    UserResponse,
    UserUpdateSchema,
)


class NotFoundError(Exception):
    """Resource not found."""


class ForbiddenError(Exception):
    """Action not permitted."""


class ValidationError(Exception):
    """Invalid input."""


def _user_to_response(user: User) -> UserResponse:
    return UserResponse(
        id=user.id,
        display_name=user.display_name,
        email=user.email,
        role=user.role,
        avatar_config=AvatarConfigSchema(
            skin_tone=user.avatar_config.skin_tone,
            outfit_id=user.avatar_config.outfit_id,
            accessory_ids=user.avatar_config.accessory_ids,
        ),
        preferences=UserPreferencesSchema(
            voice_enabled=user.preferences.voice_enabled,
            preferred_llm_tone=user.preferences.preferred_llm_tone,
            accessibility=AccessibilitySchema(
                subtitles=user.preferences.subtitles,
                font_scale=user.preferences.font_scale,
            ),
        ),
        enrolled_courses=user.enrolled_course_codes,
    )


def _course_to_detail(course: Course) -> CourseDetailSchema:
    return CourseDetailSchema(
        code=course.code,
        title=course.title,
        description=course.description,
        scenes=[
            SceneSchema(
                scene_id=s.scene_id,
                display_name=s.display_name,
                unity_scene_name=s.unity_scene_name,
                max_capacity=s.max_capacity,
            )
            for s in course.scenes
        ],
        syllabus=[
            SyllabusItemSchema(
                week=item.week,
                topic=item.topic,
                learning_objectives=item.learning_objectives,
            )
            for item in course.syllabus
        ],
        is_active=course.is_active,
    )


class GetOrCreateCurrentUser:
    def __init__(self, user_repo: UserRepository, course_repo: CourseRepository) -> None:
        self._users = user_repo
        self._courses = course_repo

    async def execute(self, firebase_claims: dict[str, Any]) -> UserResponse:
        uid = firebase_claims["uid"]
        user = await self._users.get_by_firebase_uid(uid)

        if user is None:
            default_courses = await self._courses.list_active()
            enrolled = [ObjectId(c.id) for c in default_courses[:2]]
            user = await self._users.create(
                {
                    "firebase_uid": uid,
                    "email": firebase_claims.get("email", f"{uid}@virtualcampus.ai"),
                    "display_name": firebase_claims.get("name") or "Student",
                    "role": "student",
                    "avatar_config": {
                        "skin_tone": "medium",
                        "outfit_id": "default_01",
                        "accessory_ids": [],
                    },
                    "preferences": {
                        "voice_enabled": True,
                        "preferred_llm_tone": "friendly",
                        "accessibility": {"subtitles": True, "font_scale": 1.0},
                    },
                    "enrolled_courses": enrolled,
                }
            )

        return _user_to_response(user)


class UpdateCurrentUser:
    def __init__(self, user_repo: UserRepository) -> None:
        self._users = user_repo

    async def execute(self, user_id: str, payload: UserUpdateSchema) -> UserResponse:
        updates: dict[str, Any] = {}
        if payload.display_name is not None:
            updates["display_name"] = payload.display_name
        if payload.avatar_config is not None:
            updates["avatar_config"] = payload.avatar_config.model_dump()
        if payload.preferences is not None:
            updates["preferences"] = payload.preferences.model_dump()

        user = await self._users.update(user_id, updates)
        if not user:
            raise NotFoundError("User not found")
        return _user_to_response(user)


class ListCourses:
    def __init__(self, course_repo: CourseRepository) -> None:
        self._courses = course_repo

    async def execute(self) -> list[CourseSummarySchema]:
        courses = await self._courses.list_active()
        return [
            CourseSummarySchema(
                code=c.code,
                title=c.title,
                description=c.description,
                scene_count=len(c.scenes),
            )
            for c in courses
        ]


class GetCourseDetail:
    def __init__(self, course_repo: CourseRepository) -> None:
        self._courses = course_repo

    async def execute(self, course_code: str) -> CourseDetailSchema:
        course = await self._courses.get_by_code(course_code.upper())
        if not course or not course.is_active:
            raise NotFoundError(f"Course {course_code} not found")
        return _course_to_detail(course)


class GetSceneDetail:
    def __init__(self, course_repo: CourseRepository, session_repo: SessionRepository) -> None:
        self._courses = course_repo
        self._sessions = session_repo

    async def execute(self, course_code: str, scene_id: str) -> SceneDetailSchema:
        course = await self._courses.get_by_code(course_code.upper())
        if not course:
            raise NotFoundError(f"Course {course_code} not found")

        scene = next((s for s in course.scenes if s.scene_id == scene_id), None)
        if not scene:
            raise NotFoundError(f"Scene {scene_id} not found in course {course_code}")

        occupancy = await self._sessions.count_active_in_scene(scene_id, course.id)
        if occupancy >= scene.max_capacity:
            booking_status = "full"
        elif scene.scene_id == "tech_lab" and not course.is_active:
            booking_status = "closed"
        else:
            booking_status = "open"

        return SceneDetailSchema(
            scene_id=scene.scene_id,
            display_name=scene.display_name,
            unity_scene_name=scene.unity_scene_name,
            booking_status=booking_status,
            current_occupancy=occupancy,
            max_capacity=scene.max_capacity,
        )


class CreateSession:
    def __init__(
        self,
        user_repo: UserRepository,
        course_repo: CourseRepository,
        session_repo: SessionRepository,
        settings: Settings,
    ) -> None:
        self._users = user_repo
        self._courses = course_repo
        self._sessions = session_repo
        self._settings = settings

    async def execute(self, user_id: str, payload: Any) -> SessionResponseSchema:
        course = await self._courses.get_by_code(payload.course_code.upper())
        if not course:
            raise NotFoundError(f"Course {payload.course_code} not found")

        scene = next((s for s in course.scenes if s.scene_id == payload.scene_id), None)
        if not scene:
            raise ValidationError(f"Scene {payload.scene_id} is not available for {course.code}")

        occupancy = await self._sessions.count_active_in_scene(scene.scene_id, course.id)
        if occupancy >= scene.max_capacity:
            raise ValidationError("Scene is at full capacity")

        now = datetime.now(UTC)
        session_doc = {
            "user_id": ObjectId(user_id),
            "course_id": ObjectId(course.id),
            "course_code": course.code,
            "scene_id": scene.scene_id,
            "unity_scene_name": scene.unity_scene_name,
            "status": "active",
            "started_at": now,
            "ended_at": None,
            "duration_seconds": None,
            "metadata": {
                "platform": payload.platform,
                "unity_version": payload.unity_version,
            },
        }

        session = await self._sessions.create(session_doc)
        token, expires_at = create_session_token(
            session_id=session.id,
            user_id=user_id,
            course_code=course.code,
            scene_id=scene.scene_id,
            settings=self._settings,
        )

        await self._sessions.update(
            session.id,
            {"session_token": token, "expires_at": expires_at},
        )
        await self._users.touch_last_active(user_id, now)

        return SessionResponseSchema(
            session_id=session.id,
            session_token=token,
            unity_scene_name=scene.unity_scene_name,
            expires_at=expires_at,
        )


class HeartbeatSession:
    def __init__(self, session_repo: SessionRepository, user_repo: UserRepository) -> None:
        self._sessions = session_repo
        self._users = user_repo

    async def execute(self, session_id: str, user_id: str) -> SessionDetailSchema:
        session = await self._sessions.get_by_id(session_id)
        if not session:
            raise NotFoundError("Session not found")
        if session.user_id != user_id:
            raise ForbiddenError("Not allowed to update this session")
        if session.status not in {"pending", "active"}:
            raise ValidationError("Session is not active")

        now = datetime.now(UTC)
        await self._sessions.update(session_id, {"status": "active", "started_at": now})
        await self._users.touch_last_active(user_id, now)

        updated = await self._sessions.get_by_id(session_id)
        assert updated is not None
        return SessionDetailSchema(
            id=updated.id,
            course_code=updated.course_code,
            scene_id=updated.scene_id,
            status=updated.status,
            started_at=updated.started_at,
            ended_at=updated.ended_at,
            duration_seconds=updated.duration_seconds,
            platform=updated.platform,
        )


class EndSession:
    def __init__(self, session_repo: SessionRepository) -> None:
        self._sessions = session_repo

    async def execute(self, session_id: str, user_id: str) -> SessionDetailSchema:
        session = await self._sessions.get_by_id(session_id)
        if not session:
            raise NotFoundError("Session not found")
        if session.user_id != user_id:
            raise ForbiddenError("Not allowed to end this session")

        now = datetime.now(UTC)
        duration = int((now - session.started_at).total_seconds())
        await self._sessions.update(
            session_id,
            {
                "status": "completed",
                "ended_at": now,
                "duration_seconds": duration,
            },
        )

        updated = await self._sessions.get_by_id(session_id)
        assert updated is not None
        return SessionDetailSchema(
            id=updated.id,
            course_code=updated.course_code,
            scene_id=updated.scene_id,
            status=updated.status,
            started_at=updated.started_at,
            ended_at=updated.ended_at,
            duration_seconds=updated.duration_seconds,
            platform=updated.platform,
        )


class GetActiveSessions:
    def __init__(self, session_repo: SessionRepository) -> None:
        self._sessions = session_repo

    async def execute(self) -> ActiveSessionsSchema:
        total = await self._sessions.count_active()
        labs = await self._sessions.count_active_labs()
        by_scene = await self._sessions.count_active_by_scene()
        return ActiveSessionsSchema(
            total_active=total,
            labs_running=labs,
            by_scene=by_scene,
        )
