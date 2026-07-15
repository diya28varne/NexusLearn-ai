"""MongoDB media asset repository."""

from __future__ import annotations

from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoMediaRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.media_assets
        self._courses = db.courses

    async def list_by_course(self, course_code: str, lesson_id: str | None = None) -> list[dict[str, Any]]:
        course = await self._courses.find_one({"code": course_code.upper()}, {"_id": 1})
        if not course:
            return []

        query: dict[str, Any] = {"course_id": course["_id"]}
        if lesson_id:
            query["lesson_id"] = lesson_id

        cursor = self._collection.find(query).sort("title", 1)
        docs = await cursor.to_list(length=100)
        return [self._to_response(doc, course_code.upper()) for doc in docs]

    async def get_by_id(self, media_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"_id": ObjectId(media_id)})
        if not doc:
            return None
        course = await self._courses.find_one({"_id": doc["course_id"]}, {"code": 1})
        code = course["code"] if course else ""
        return self._to_response(doc, code)

    async def upsert_seed(self, asset: dict[str, Any]) -> dict[str, Any]:
        key = {
            "course_id": asset["course_id"],
            "lesson_id": asset["lesson_id"],
            "title": asset["title"],
        }
        await self._collection.update_one(key, {"$set": asset}, upsert=True)
        doc = await self._collection.find_one(key)
        course = await self._courses.find_one({"_id": doc["course_id"]}, {"code": 1})
        return self._to_response(doc, course["code"])

    @staticmethod
    def _to_response(doc: dict[str, Any], course_code: str) -> dict[str, Any]:
        return {
            "id": str(doc["_id"]),
            "course_code": course_code,
            "lesson_id": doc.get("lesson_id", ""),
            "type": doc.get("type", "slide"),
            "title": doc.get("title", ""),
            "storage_url": doc.get("storage_url", ""),
            "thumbnail_url": doc.get("thumbnail_url"),
            "page_count": doc.get("page_count"),
            "duration_seconds": doc.get("duration_seconds"),
        }
