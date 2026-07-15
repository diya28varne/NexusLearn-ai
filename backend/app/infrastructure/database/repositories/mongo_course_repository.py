"""MongoDB implementation of CourseRepository."""

from __future__ import annotations

from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.domain.entities import Course
from app.domain.repositories import CourseRepository
from app.infrastructure.database.mappers import course_from_document


class MongoCourseRepository(CourseRepository):
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.courses

    async def list_active(self) -> list[Course]:
        cursor = self._collection.find({"is_active": True}).sort("code", 1)
        docs = await cursor.to_list(length=100)
        return [course_from_document(doc) for doc in docs]

    async def get_by_code(self, code: str) -> Course | None:
        doc = await self._collection.find_one({"code": code.upper()})
        return course_from_document(doc) if doc else None

    async def get_by_id(self, course_id: str) -> Course | None:
        doc = await self._collection.find_one({"_id": ObjectId(course_id)})
        return course_from_document(doc) if doc else None

    async def upsert_seed(self, course: dict[str, Any]) -> Course:
        code = course["code"].upper()
        await self._collection.update_one({"code": code}, {"$set": course}, upsert=True)
        doc = await self._collection.find_one({"code": code})
        return course_from_document(doc)
