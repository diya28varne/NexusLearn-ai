"""MongoDB whiteboard state repository."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoWhiteboardRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._collection = db.whiteboard_states
        self._sessions = db.sessions

    async def get_state(self, session_id: str) -> dict[str, Any] | None:
        doc = await self._collection.find_one({"session_id": ObjectId(session_id)})
        if not doc:
            return None
        return self._to_response(doc, session_id)

    async def save_state(self, session_id: str, strokes: list[dict[str, Any]]) -> dict[str, Any]:
        now = datetime.now(UTC)
        session_oid = ObjectId(session_id)
        payload = {
            "session_id": session_oid,
            "strokes": strokes,
            "updated_at": now,
        }
        await self._collection.update_one(
            {"session_id": session_oid},
            {"$set": payload},
            upsert=True,
        )
        doc = await self._collection.find_one({"session_id": session_oid})
        return self._to_response(doc, session_id)

    async def session_exists(self, session_id: str, user_id: str) -> bool:
        doc = await self._sessions.find_one({"_id": ObjectId(session_id)}, {"user_id": 1})
        return doc is not None and str(doc["user_id"]) == user_id

    @staticmethod
    def _to_response(doc: dict[str, Any], session_id: str) -> dict[str, Any]:
        return {
            "session_id": session_id,
            "strokes": doc.get("strokes", []),
            "updated_at": doc.get("updated_at", datetime.now(UTC)).isoformat(),
        }
