"""Career & placement dependency factory."""

from __future__ import annotations

from app.api.v1.deps import build_twin_service
from app.application.services.career_service import CareerService
from app.core.config import get_settings
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_career_repository import MongoCareerRepository
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository


def build_career_service() -> CareerService:
    settings = get_settings()
    db = get_database()
    return CareerService(
        career_repo=MongoCareerRepository(db),
        course_repo=MongoCourseRepository(db),
        twin_repo=MongoTwinRepository(db),
        orchestrator=AIOrchestrator(settings),
        twin_service=build_twin_service(),
    )
