"""MongoDB implementation of SessionRepository."""

from __future__ import annotations

from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.entities import Session
from app.domain.repositories import SessionRepository
from app.infrastructure.database.mappers import session_from_document


class MongoSessionRepository(SessionRepository):
    LAB_SCENES = {"tech_lab"}

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.sessions
        self._courses = db.courses

    async def _unity_scene_name(self, course_id: str, scene_id: str) -> str:
        course = await self._courses.find_one({"_id": ObjectId(course_id)}, {"scenes": 1})
        if not course:
            return ""
        for scene in course.get("scenes", []):
            if scene["scene_id"] == scene_id:
                return scene["unity_scene_name"]
        return ""

    async def create(self, session: dict[str, Any]) -> Session:
        result = await self._collection.insert_one(session)
        doc = await self._collection.find_one({"_id": result.inserted_id})
        unity_name = await self._unity_scene_name(str(doc["course_id"]), doc["scene_id"])
        return session_from_document(doc, unity_name)

    async def get_by_id(self, session_id: str) -> Session | None:
        doc = await self._collection.find_one({"_id": ObjectId(session_id)})
        if not doc:
            return None
        unity_name = await self._unity_scene_name(str(doc["course_id"]), doc["scene_id"])
        return session_from_document(doc, unity_name)

    async def update(self, session_id: str, updates: dict[str, Any]) -> Session | None:
        await self._collection.update_one({"_id": ObjectId(session_id)}, {"$set": updates})
        return await self.get_by_id(session_id)

    async def count_active(self) -> int:
        return await self._collection.count_documents({"status": "active"})

    async def count_active_by_scene(self) -> dict[str, int]:
        pipeline = [
            {"$match": {"status": "active"}},
            {"$group": {"_id": "$scene_id", "count": {"$sum": 1}}},
        ]
        results = await self._collection.aggregate(pipeline).to_list(length=50)
        return {item["_id"]: item["count"] for item in results}

    async def count_active_labs(self) -> int:
        return await self._collection.count_documents(
            {"status": "active", "scene_id": {"$in": list(self.LAB_SCENES)}}
        )

    async def count_active_in_scene(self, scene_id: str, course_id: str | None = None) -> int:
        query: dict[str, Any] = {"status": "active", "scene_id": scene_id}
        if course_id:
            query["course_id"] = ObjectId(course_id)
        return await self._collection.count_documents(query)
