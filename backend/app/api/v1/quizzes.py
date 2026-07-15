"""Quiz submission endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.responses import success_response
from app.application.services.ai_tutor_service import AITutorService
from app.application.use_cases import NotFoundError, ValidationError
from app.core.config import Settings, get_settings
from app.core.dependencies import AuthenticatedUser, get_current_user, get_user_repository
from app.domain.repositories import UserRepository
from app.infrastructure.ai.orchestrator import AIOrchestrator
from app.infrastructure.ai.rate_limiter import AIRateLimiter
from app.api.v1.deps import build_twin_service
from app.api.v1.library_deps import build_library_service
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_ai_repository import (
    MongoAILogRepository,
    MongoQuizRepository,
    MongoWeakAreaRepository,
)
from app.schemas.ai import SubmitQuizRequestSchema

router = APIRouter(prefix="/quizzes", tags=["Quizzes"])

_rate_limiter = AIRateLimiter(max_requests=30)


def get_ai_tutor_service(
    settings: Annotated[Settings, Depends(get_settings)],
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> AITutorService:
    db = get_database()
    orchestrator = AIOrchestrator(settings)
    return AITutorService(
        settings=settings,
        orchestrator=orchestrator,
        user_repo=user_repo,
        ai_log_repo=MongoAILogRepository(db),
        weak_area_repo=MongoWeakAreaRepository(db),
        quiz_repo=MongoQuizRepository(db),
        rate_limiter=_rate_limiter,
        twin_service=build_twin_service(),
        library_service=build_library_service(),
    )


@router.post("/{quiz_id}/submit")
async def submit_quiz(
    request: Request,
    quiz_id: str,
    payload: SubmitQuizRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AITutorService, Depends(get_ai_tutor_service)],
):
    try:
        result = await service.submit_quiz(current_user.id, quiz_id, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body
