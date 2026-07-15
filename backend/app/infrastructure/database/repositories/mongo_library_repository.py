"""MongoDB repository for library documents."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoLibraryRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._documents = db.library_documents

    async def insert_document(self, doc: dict[str, Any]) -> str:
        result = await self._documents.insert_one(doc)
        return str(result.inserted_id)

    async def get_by_id(self, document_id: str) -> dict[str, Any] | None:
        try:
            oid = ObjectId(document_id)
        except Exception:
            return None
        return await self._documents.find_one({"_id": oid})

    async def list_for_course(self, course_id: ObjectId) -> list[dict[str, Any]]:
        cursor = self._documents.find({"course_id": course_id}).sort("uploaded_at", -1)
        return await cursor.to_list(length=100)

    async def update_status(
        self,
        document_id: ObjectId,
        *,
        status: str,
        chunk_count: int | None = None,
    ) -> None:
        update: dict[str, Any] = {"status": status, "updated_at": datetime.now(UTC)}
        if chunk_count is not None:
            update["chunk_count"] = chunk_count
        await self._documents.update_one({"_id": document_id}, {"$set": update})

    async def save_generated(
        self,
        document_id: ObjectId,
        *,
        summary: str | None = None,
        key_points: list[str] | None = None,
        flashcards: list[dict[str, str]] | None = None,
    ) -> None:
        update: dict[str, Any] = {"updated_at": datetime.now(UTC)}
        if summary is not None:
            update["summary"] = summary
        if key_points is not None:
            update["key_points"] = key_points
        if flashcards is not None:
            update["flashcards"] = flashcards
        await self._documents.update_one({"_id": document_id}, {"$set": update})
