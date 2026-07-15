"""MongoDB repository for Digital Twin documents."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


def _default_dimensions() -> dict[str, Any]:
    return {
        "learning_speed": 0.5,
        "focus_level": 0.5,
        "memory_retention": 0.5,
        "confidence_level": 0.5,
        "attendance_rate": 0.5,
        "coding_ability": 0.5,
        "communication_skills": 0.5,
        "interview_readiness": 0.5,
        "career_goal": "",
        "learning_style": "visual",
    }


def _default_inferred_signals() -> dict[str, Any]:
    return {
        "prefers_voice": False,
        "avg_session_minutes": 0.0,
        "peak_focus_hour_utc": 12,
    }


class MongoTwinRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._twins = db.digital_twins
        self._snapshots = db.twin_snapshots
        self._events = db.twin_events

    async def get_by_user_course(self, user_id: str, course_id: ObjectId) -> dict[str, Any] | None:
        return await self._twins.find_one(
            {"user_id": ObjectId(user_id), "course_id": course_id},
        )

    async def ensure_twin(self, user_id: str, course_id: ObjectId) -> dict[str, Any]:
        existing = await self.get_by_user_course(user_id, course_id)
        if existing:
            return existing

        now = datetime.now(UTC)
        doc = {
            "user_id": ObjectId(user_id),
            "course_id": course_id,
            "version": 1,
            "updated_at": now,
            "dimensions": _default_dimensions(),
            "topic_mastery": {},
            "inferred_signals": _default_inferred_signals(),
        }
        try:
            result = await self._twins.insert_one(doc)
            doc["_id"] = result.inserted_id
        except Exception as exc:
            if getattr(exc, "code", None) != 11000:
                raise
            existing = await self.get_by_user_course(user_id, course_id)
            if existing:
                return existing
            raise
        return doc

    async def save_twin(self, twin: dict[str, Any]) -> None:
        twin_id = twin["_id"]
        twin["updated_at"] = datetime.now(UTC)
        twin["version"] = int(twin.get("version", 0)) + 1
        await self._twins.replace_one({"_id": twin_id}, twin)

    async def append_event(
        self,
        *,
        user_id: str,
        course_id: ObjectId,
        event_type: str,
        payload: dict[str, Any],
        delta: dict[str, Any] | None = None,
    ) -> None:
        await self._events.insert_one(
            {
                "user_id": ObjectId(user_id),
                "course_id": course_id,
                "event_type": event_type,
                "payload": payload,
                "delta": delta or {},
                "created_at": datetime.now(UTC),
            }
        )

    async def append_snapshot(
        self,
        *,
        user_id: str,
        course_id: ObjectId,
        knowledge_score: float,
        dimensions: dict[str, Any],
    ) -> None:
        now = datetime.now(UTC)
        await self._snapshots.update_one(
            {
                "user_id": ObjectId(user_id),
                "course_id": course_id,
                "date": now.strftime("%Y-%m-%d"),
            },
            {
                "$set": {
                    "knowledge_score": knowledge_score,
                    "dimensions": dimensions,
                    "updated_at": now,
                },
                "$setOnInsert": {
                    "user_id": ObjectId(user_id),
                    "course_id": course_id,
                    "date": now.strftime("%Y-%m-%d"),
                    "created_at": now,
                },
            },
            upsert=True,
        )

    async def list_snapshots(
        self,
        user_id: str,
        course_id: ObjectId,
        days: int = 30,
    ) -> list[dict[str, Any]]:
        cursor = self._snapshots.find(
            {"user_id": ObjectId(user_id), "course_id": course_id},
        ).sort("date", -1).limit(days)
        return await cursor.to_list(length=days)
