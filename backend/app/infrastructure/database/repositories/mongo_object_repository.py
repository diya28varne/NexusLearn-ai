"""MongoDB interactive object repository."""

from __future__ import annotations

from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoInteractiveObjectRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.interactive_objects
        self._courses = db.courses

    async def list_by_scene(self, course_code: str, scene_id: str) -> list[dict[str, Any]]:
        course = await self._courses.find_one({"code": course_code.upper()}, {"_id": 1})
        if not course:
            return []

        cursor = self._collection.find(
            {"course_id": course["_id"], "scene_id": scene_id}
        ).sort("display_name", 1)
        docs = await cursor.to_list(length=100)
        return [self._to_response(doc, course_code.upper()) for doc in docs]

    async def get_by_object_id(self, object_id: str, scene_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"object_id": object_id, "scene_id": scene_id})
        if not doc:
            return None
        course = await self._courses.find_one({"_id": doc["course_id"]}, {"code": 1})
        code = course["code"] if course else ""
        return self._to_response(doc, code)

    async def upsert_seed(self, asset: dict[str, Any]) -> dict[str, Any]:
        key = {
            "course_id": asset["course_id"],
            "scene_id": asset["scene_id"],
            "object_id": asset["object_id"],
        }
        await self._collection.update_one(key, {"$set": asset}, upsert=True)
        doc = await self._collection.find_one(key)
        course = await self._courses.find_one({"_id": doc["course_id"]}, {"code": 1})
        return self._to_response(doc, course["code"] if course else "")

    @staticmethod
    def _to_response(doc: dict[str, Any], course_code: str) -> dict[str, Any]:
        return {
            "id": str(doc["_id"]),
            "object_id": doc["object_id"],
            "scene_id": doc["scene_id"],
            "course_code": course_code,
            "display_name": doc.get("display_name", ""),
            "description": doc.get("description", ""),
            "knowledge_tags": doc.get("knowledge_tags", []),
            "animation_triggers": doc.get("animation_triggers", []),
            "difficulty_level": doc.get("difficulty_level", 1),
            "prefab_reference": doc.get("prefab_reference"),
        }
