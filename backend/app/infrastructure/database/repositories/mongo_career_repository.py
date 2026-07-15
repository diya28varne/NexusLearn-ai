"""MongoDB repository for career & placement data."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase


class MongoCareerRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._templates = db.placement_company_templates
        self._readiness = db.placement_readiness
        self._interviews = db.mock_interviews
        self._resumes = db.resume_analyses

    async def upsert_template(self, template: dict[str, Any]) -> None:
        await self._templates.update_one(
            {"company_key": template["company_key"], "role_key": template["role_key"]},
            {"$set": template},
            upsert=True,
        )

    async def list_templates(self) -> list[dict[str, Any]]:
        cursor = self._templates.find({}).sort("company_key", 1)
        return await cursor.to_list(length=20)

    async def get_template(self, company_key: str) -> dict[str, Any] | None:
        return await self._templates.find_one({"company_key": company_key.lower()})

    async def save_resume_analysis(self, doc: dict[str, Any]) -> str:
        doc.setdefault("created_at", datetime.now(UTC))
        result = await self._resumes.insert_one(doc)
        return str(result.inserted_id)

    async def get_latest_resume_score(self, user_id: str) -> float | None:
        doc = await self._resumes.find_one(
            {"user_id": ObjectId(user_id)},
            sort=[("created_at", -1)],
        )
        if not doc:
            return None
        return float(doc.get("ats_score", 0.5))

    async def create_interview(self, doc: dict[str, Any]) -> str:
        doc.setdefault("created_at", datetime.now(UTC))
        doc.setdefault("status", "in_progress")
        result = await self._interviews.insert_one(doc)
        return str(result.inserted_id)

    async def get_interview(self, interview_id: str) -> dict[str, Any] | None:
        try:
            oid = ObjectId(interview_id)
        except Exception:
            return None
        return await self._interviews.find_one({"_id": oid})

    async def complete_interview(self, interview_id: ObjectId, update: dict[str, Any]) -> None:
        update["status"] = "completed"
        update["completed_at"] = datetime.now(UTC)
        await self._interviews.update_one({"_id": interview_id}, {"$set": update})

    async def list_interviews_for_user(self, user_id: str, limit: int = 10) -> list[dict[str, Any]]:
        cursor = self._interviews.find({"user_id": ObjectId(user_id)}).sort("created_at", -1)
        return await cursor.to_list(length=limit)

    async def avg_mock_score(self, user_id: str, company_key: str | None = None) -> float | None:
        query: dict[str, Any] = {
            "user_id": ObjectId(user_id),
            "status": "completed",
            "overall_score": {"$exists": True},
        }
        if company_key:
            query["company_key"] = company_key.lower()
        pipeline = [
            {"$match": query},
            {"$group": {"_id": None, "avg": {"$avg": "$overall_score"}}},
        ]
        rows = await self._interviews.aggregate(pipeline).to_list(length=1)
        if not rows or rows[0].get("avg") is None:
            return None
        return float(rows[0]["avg"])

    async def cache_readiness(self, user_id: str, course_code: str, companies: list[dict[str, Any]]) -> None:
        await self._readiness.update_one(
            {"user_id": ObjectId(user_id), "course_code": course_code.upper()},
            {
                "$set": {
                    "companies": companies,
                    "updated_at": datetime.now(UTC),
                }
            },
            upsert=True,
        )
