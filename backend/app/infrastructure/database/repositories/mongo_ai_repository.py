"""MongoDB AI interaction log repository."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoAILogRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.ai_interaction_logs

    async def log(self, entry: dict[str, Any]) -> None:
        entry.setdefault("created_at", datetime.now(UTC))
        await self._collection.insert_one(entry)

    async def count_today(self) -> int:
        start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        return await self._collection.count_documents({"created_at": {"$gte": start}})

    async def avg_latency_today_ms(self) -> float:
        start = datetime.now(UTC).replace(hour=0, minute=0, second=0, microsecond=0)
        pipeline = [
            {"$match": {"created_at": {"$gte": start}}},
            {"$group": {"_id": None, "avg": {"$avg": "$latency_ms"}}},
        ]
        result = await self._collection.aggregate(pipeline).to_list(length=1)
        if not result or result[0].get("avg") is None:
            return 0.0
        return float(result[0]["avg"])


class MongoWeakAreaRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.weak_areas
        self._courses = db.courses

    async def list_topics(self, user_id: str, course_code: str) -> list[str]:
        course = await self._courses.find_one({"code": course_code.upper()}, {"_id": 1})
        if not course:
            return []

        cursor = self._collection.find(
            {"user_id": ObjectId(user_id), "course_id": course["_id"], "recommended_revision": True},
            {"topic": 1},
        ).sort("last_error_at", -1)
        docs = await cursor.to_list(length=20)
        return [doc["topic"] for doc in docs]

    async def upsert_weak_topic(
        self,
        *,
        user_id: str,
        course_id: ObjectId,
        topic: str,
    ) -> None:
        now = datetime.now(UTC)
        await self._collection.update_one(
            {"user_id": ObjectId(user_id), "course_id": course_id, "topic": topic},
            {
                "$inc": {"error_count": 1},
                "$set": {"last_error_at": now, "recommended_revision": True, "updated_at": now},
                "$setOnInsert": {"mastery_level": 0.3},
            },
            upsert=True,
        )


class MongoQuizRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.generated_quizzes
        self._results = db.quiz_results
        self._courses = db.courses

    async def save_generated_quiz(self, quiz: dict[str, Any]) -> dict[str, Any]:
        await self._collection.insert_one(quiz)
        return quiz

    async def get_quiz(self, quiz_id: str) -> dict[str, Any] | None:
        return await self._collection.find_one({"quiz_id": quiz_id})

    async def save_result(self, result: dict[str, Any]) -> dict[str, Any]:
        insert = await self._results.insert_one(result)
        result["_id"] = insert.inserted_id
        return result

    async def get_course_id(self, course_code: str) -> ObjectId | None:
        course = await self._courses.find_one({"code": course_code.upper()}, {"_id": 1})
        return course["_id"] if course else None
