"""MongoDB analytics queries and daily rollup storage."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoAnalyticsRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._daily = db.analytics_daily
        self._users = db.users
        self._sessions = db.sessions
        self._ai_logs = db.ai_interaction_logs
        self._courses = db.courses
        self._weak_areas = db.weak_areas
        self._quiz_results = db.quiz_results

    async def count_students_online(self, within_minutes: int = 15) -> int:
        cutoff = datetime.now(UTC) - timedelta(minutes=within_minutes)
        online = await self._users.count_documents({"last_active_at": {"$gte": cutoff}})
        if online > 0:
            return online
        return await self._sessions.count_documents({"status": "active"})

    async def get_yesterday_online_peak(self) -> int:
        yesterday = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=1)
        doc = await self._daily.find_one({"date": yesterday})
        return int(doc.get("students_online_peak", 0)) if doc else 0

    async def ai_queries_for_course_today(self, course_code: str) -> int:
        start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        return await self._ai_logs.count_documents(
            {"created_at": {"$gte": start}, "context.course_code": course_code.upper()}
        )

    async def ai_performance_series(self, hours: int = 24) -> list[dict[str, Any]]:
        start = datetime.now(UTC) - timedelta(hours=hours)
        pipeline = [
            {"$match": {"created_at": {"$gte": start}}},
            {
                "$group": {
                    "_id": {
                        "$dateToString": {"format": "%Y-%m-%dT%H:00:00Z", "date": "$created_at"},
                    },
                    "query_count": {"$sum": 1},
                    "avg_latency_ms": {"$avg": "$latency_ms"},
                }
            },
            {"$sort": {"_id": 1}},
        ]
        return await self._ai_logs.aggregate(pipeline).to_list(length=hours + 1)

    async def upsert_daily_rollup(self, rollup: dict[str, Any]) -> None:
        day = rollup["date"]
        await self._daily.update_one({"date": day}, {"$set": rollup}, upsert=True)

    async def list_weak_areas_for_user(self, user_id: str, course_id: ObjectId) -> list[dict[str, Any]]:
        cursor = self._weak_areas.find(
            {"user_id": ObjectId(user_id), "course_id": course_id},
        ).sort("last_error_at", -1)
        return await cursor.to_list(length=20)

    async def list_recent_quiz_results(self, user_id: str, limit: int = 5) -> list[dict[str, Any]]:
        cursor = self._quiz_results.find({"user_id": ObjectId(user_id)}).sort("taken_at", -1)
        return await cursor.to_list(length=limit)

    async def count_active_sessions_for_course(self, course_id: ObjectId) -> int:
        return await self._sessions.count_documents({"status": "active", "course_id": course_id})
