"""Migrate weak_areas documents into digital_twins.topic_mastery."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.application.services.twin_service import TwinService
from app.core.config import get_settings
from app.infrastructure.database.mongodb import close_mongo_connection, connect_to_mongo
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository


async def migrate() -> None:
    settings = get_settings()
    db = await connect_to_mongo(settings)
    twin_service = TwinService(
        twin_repo=MongoTwinRepository(db),
        course_repo=MongoCourseRepository(db),
    )

    cursor = db.weak_areas.find({})
    groups: dict[tuple[str, str], list] = {}
    async for doc in cursor:
        key = (str(doc["user_id"]), str(doc["course_id"]))
        groups.setdefault(key, []).append(doc)

    migrated = 0
    for (user_id, course_id_str), docs in groups.items():
        from bson import ObjectId

        await twin_service.import_from_weak_areas(user_id, ObjectId(course_id_str), docs)
        migrated += 1

    print(f"Migrated {migrated} user/course pairs from weak_areas to digital_twins")
    await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(migrate())
