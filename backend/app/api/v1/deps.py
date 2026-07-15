"""Shared FastAPI dependency factories for v1 routes."""

from __future__ import annotations

from app.application.services.twin_service import TwinService
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository


def build_twin_service() -> TwinService:
    db = get_database()
    return TwinService(
        twin_repo=MongoTwinRepository(db),
        course_repo=MongoCourseRepository(db),
    )
