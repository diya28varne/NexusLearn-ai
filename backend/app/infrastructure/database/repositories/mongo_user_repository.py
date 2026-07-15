"""MongoDB implementation of UserRepository."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.entities import User
from app.domain.repositories import UserRepository
from app.infrastructure.database.mappers import user_from_document


class MongoUserRepository(UserRepository):
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.users
        self._courses = db.courses

    async def _resolve_course_codes(self, course_ids: list[str]) -> list[str]:
        if not course_ids:
            return []
        object_ids = [ObjectId(cid) for cid in course_ids]
        cursor = self._courses.find({"_id": {"$in": object_ids}}, {"code": 1})
        docs = await cursor.to_list(length=100)
        return [doc["code"] for doc in docs]

    async def get_by_firebase_uid(self, firebase_uid: str) -> User | None:
        doc = await self._collection.find_one({"firebase_uid": firebase_uid})
        if not doc:
            return None
        codes = await self._resolve_course_codes([str(cid) for cid in doc.get("enrolled_courses", [])])
        return user_from_document(doc, codes)

    async def get_by_id(self, user_id: str) -> User | None:
        doc = await self._collection.find_one({"_id": ObjectId(user_id)})
        if not doc:
            return None
        codes = await self._resolve_course_codes([str(cid) for cid in doc.get("enrolled_courses", [])])
        return user_from_document(doc, codes)

    async def create(self, user: dict[str, Any]) -> User:
        now = datetime.now(UTC)
        user.setdefault("created_at", now)
        user.setdefault("updated_at", now)
        user.setdefault("last_active_at", now)
        result = await self._collection.insert_one(user)
        doc = await self._collection.find_one({"_id": result.inserted_id})
        codes = await self._resolve_course_codes([str(cid) for cid in doc.get("enrolled_courses", [])])
        return user_from_document(doc, codes)

    async def update(self, user_id: str, updates: dict[str, Any]) -> User | None:
        updates["updated_at"] = datetime.now(UTC)
        await self._collection.update_one({"_id": ObjectId(user_id)}, {"$set": updates})
        return await self.get_by_id(user_id)

    async def touch_last_active(self, user_id: str, timestamp: datetime) -> None:
        await self._collection.update_one(
            {"_id": ObjectId(user_id)},
            {"$set": {"last_active_at": timestamp, "updated_at": timestamp}},
        )
