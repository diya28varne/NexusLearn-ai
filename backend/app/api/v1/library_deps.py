"""Shared dependency factories — library."""

from __future__ import annotations

from app.application.services.adaptive_service import AdaptiveService
from app.application.services.library_service import LibraryService
from app.core.config import get_settings
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_knowledge_repository import MongoKnowledgeRepository
from app.infrastructure.database.repositories.mongo_library_repository import MongoLibraryRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository
from app.infrastructure.vectors import get_vector_store
from app.api.v1.deps import build_twin_service


def build_adaptive_service() -> AdaptiveService:
    db = get_database()
    twin_service = build_twin_service()
    return AdaptiveService(
        knowledge_repo=MongoKnowledgeRepository(db),
        course_repo=MongoCourseRepository(db),
        twin_service=twin_service,
        twin_repo=MongoTwinRepository(db),
    )


def build_library_service() -> LibraryService:
    settings = get_settings()
    db = get_database()
    return LibraryService(
        settings=settings,
        library_repo=MongoLibraryRepository(db),
        course_repo=MongoCourseRepository(db),
        vector_store=get_vector_store(settings),
        orchestrator=AIOrchestrator(settings),
        adaptive_service=build_adaptive_service(),
    )
