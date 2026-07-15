"""AI tutor API endpoints."""

from __future__ import annotations

import json
from typing import Annotated

from fastapi import APIRouter, Depends, Form, HTTPException, Request, UploadFile

from app.api.responses import success_response
from app.application.services.ai_tutor_service import AIUnavailableError, AITutorService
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
from app.schemas.ai import (
    ChatRequestSchema,
    ChatResponseSchema,
    ExplainObjectRequestSchema,
    GenerateQuizRequestSchema,
    SubmitQuizRequestSchema,
    TutorContextSchema,
)

router = APIRouter(prefix="/ai", tags=["AI Tutor"])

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


@router.post("/chat")
async def ai_chat(
    request: Request,
    payload: ChatRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AITutorService, Depends(get_ai_tutor_service)],
):
    try:
        result = await service.chat(current_user.id, payload)
    except AIUnavailableError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.post("/speech")
async def ai_speech(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AITutorService, Depends(get_ai_tutor_service)],
    transcript: Annotated[str | None, Form()] = None,
    session_id: Annotated[str | None, Form()] = None,
    context_json: Annotated[str | None, Form()] = None,
    audio: UploadFile | None = None,
):
    """Voice tutoring. Provide transcript directly in dev, or upload audio for future STT."""
    del audio  # STT integration point for OpenAI Whisper in production

    if not transcript:
        transcript = "Explain the current lesson in simple terms."

    context_data = json.loads(context_json) if context_json else {}
    context = TutorContextSchema(**context_data)

    try:
        result = await service.speech(
            current_user.id,
            transcript=transcript,
            session_id=session_id,
            context=context,
        )
    except AIUnavailableError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc

    body, _ = success_response(request, result)
    return body


@router.post("/explain-object")
async def ai_explain_object(
    request: Request,
    payload: ExplainObjectRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AITutorService, Depends(get_ai_tutor_service)],
):
    try:
        result = await service.explain_object(current_user.id, payload)
    except AIUnavailableError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.post("/generate-quiz")
async def ai_generate_quiz(
    request: Request,
    payload: GenerateQuizRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AITutorService, Depends(get_ai_tutor_service)],
):
    try:
        result = await service.generate_quiz(current_user.id, payload)
    except AIUnavailableError as exc:
        raise HTTPException(status_code=429, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body
