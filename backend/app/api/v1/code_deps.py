"""Coding playground dependency factory."""

from __future__ import annotations

from app.api.v1.deps import build_twin_service
from app.application.services.code_service import CodePlaygroundService
from app.core.config import get_settings
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_code_repository import MongoCodeRepository
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository


def build_code_service() -> CodePlaygroundService:
    settings = get_settings()
    db = get_database()
    return CodePlaygroundService(
        settings=settings,
        code_repo=MongoCodeRepository(db),
        course_repo=MongoCourseRepository(db),
        orchestrator=AIOrchestrator(settings),
        twin_service=build_twin_service(),
    )
