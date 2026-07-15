"""MongoDB repository for code playground submissions."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoCodeRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._submissions = db.code_submissions

    async def save_submission(self, doc: dict[str, Any]) -> str:
        doc.setdefault("created_at", datetime.now(UTC))
        result = await self._submissions.insert_one(doc)
        return str(result.inserted_id)

    async def list_for_user(self, user_id: str, limit: int = 20) -> list[dict[str, Any]]:
        cursor = self._submissions.find({"user_id": ObjectId(user_id)}).sort("created_at", -1)
        return await cursor.to_list(length=limit)
