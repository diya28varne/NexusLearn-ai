"""MongoDB repository for knowledge graph nodes."""

from __future__ import annotations

from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoKnowledgeRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._nodes = db.knowledge_nodes
        self._feedback = db.adaptive_recommendations

    async def list_nodes_for_course(self, course_id: ObjectId) -> list[dict[str, Any]]:
        cursor = self._nodes.find({"course_id": course_id}).sort("order", 1)
        return await cursor.to_list(length=100)

    async def save_feedback(
        self,
        *,
        user_id: str,
        course_id: ObjectId,
        node_key: str,
        resource_id: str,
        accepted: bool,
    ) -> None:
        from datetime import UTC, datetime

        await self._feedback.insert_one(
            {
                "user_id": ObjectId(user_id),
                "course_id": course_id,
                "node_key": node_key,
                "resource_id": resource_id,
                "accepted": accepted,
                "created_at": datetime.now(UTC),
            }
        )
