"""Document-to-entity mappers for MongoDB collections."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId

from app.domain.entities import AvatarConfig, Course, Scene, Session, SyllabusItem, User, UserPreferences


def _oid(value: Any) -> str:
    return str(value) if isinstance(value, ObjectId) else str(value)


def _dt(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=UTC)
    return datetime.now(UTC)


def user_from_document(doc: dict[str, Any], course_codes: list[str] | None = None) -> User:
    avatar = doc.get("avatar_config") or {}
    prefs = doc.get("preferences") or {}
    accessibility = prefs.get("accessibility") or {}

    return User(
        id=_oid(doc["_id"]),
        firebase_uid=doc["firebase_uid"],
        email=doc.get("email", ""),
        display_name=doc.get("display_name", ""),
        role=doc.get("role", "student"),
        avatar_config=AvatarConfig(
            skin_tone=avatar.get("skin_tone", "medium"),
            outfit_id=avatar.get("outfit_id", "default_01"),
            accessory_ids=avatar.get("accessory_ids", []),
        ),
        preferences=UserPreferences(
            voice_enabled=prefs.get("voice_enabled", True),
            preferred_llm_tone=prefs.get("preferred_llm_tone", "friendly"),
            subtitles=accessibility.get("subtitles", True),
            font_scale=accessibility.get("font_scale", 1.0),
        ),
        enrolled_course_ids=[_oid(cid) for cid in doc.get("enrolled_courses", [])],
        enrolled_course_codes=course_codes or [],
        created_at=_dt(doc.get("created_at")),
        updated_at=_dt(doc.get("updated_at")),
        last_active_at=_dt(doc.get("last_active_at")),
    )


def course_from_document(doc: dict[str, Any]) -> Course:
    scenes = [
        Scene(
            scene_id=s["scene_id"],
            display_name=s["display_name"],
            unity_scene_name=s["unity_scene_name"],
            max_capacity=s.get("max_capacity", 30),
        )
        for s in doc.get("scenes", [])
    ]
    syllabus = [
        SyllabusItem(
            week=item["week"],
            topic=item["topic"],
            learning_objectives=item.get("learning_objectives", []),
        )
        for item in doc.get("syllabus", [])
    ]

    instructor_id = doc.get("instructor_id")
    return Course(
        id=_oid(doc["_id"]),
        code=doc["code"],
        title=doc["title"],
        description=doc.get("description", ""),
        instructor_id=_oid(instructor_id) if instructor_id else None,
        scenes=scenes,
        syllabus=syllabus,
        is_active=doc.get("is_active", True),
        created_at=_dt(doc.get("created_at")),
    )


def session_from_document(doc: dict[str, Any], unity_scene_name: str = "") -> Session:
    metadata = doc.get("metadata") or {}
    return Session(
        id=_oid(doc["_id"]),
        session_token=doc.get("session_token", ""),
        user_id=_oid(doc["user_id"]),
        course_id=_oid(doc["course_id"]),
        course_code=doc.get("course_code", ""),
        scene_id=doc["scene_id"],
        unity_scene_name=unity_scene_name or doc.get("unity_scene_name", ""),
        status=doc.get("status", "pending"),
        started_at=_dt(doc.get("started_at")),
        ended_at=_dt(doc["ended_at"]) if doc.get("ended_at") else None,
        duration_seconds=doc.get("duration_seconds"),
        platform=metadata.get("platform", "desktop"),
        expires_at=_dt(doc["expires_at"]) if doc.get("expires_at") else None,
    )
