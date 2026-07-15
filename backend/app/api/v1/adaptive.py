"""Adaptive learning endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.responses import success_response
from app.api.v1.deps import build_twin_service
from app.application.services.adaptive_service import AdaptiveService
from app.application.use_cases import NotFoundError
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_knowledge_repository import MongoKnowledgeRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository
from app.schemas.adaptive import AdaptiveFeedbackRequestSchema

router = APIRouter(prefix="/adaptive", tags=["Adaptive Learning"])


def get_adaptive_service() -> AdaptiveService:
    db = get_database()
    twin_service = build_twin_service()
    return AdaptiveService(
        knowledge_repo=MongoKnowledgeRepository(db),
        course_repo=MongoCourseRepository(db),
        twin_service=twin_service,
        twin_repo=MongoTwinRepository(db),
    )


@router.get("/next")
async def get_next_recommendation(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AdaptiveService, Depends(get_adaptive_service)],
    course_code: Annotated[str, Query()] = "CS301",
    minutes_available: Annotated[int, Query(ge=5, le=480)] = 60,
):
    try:
        result = await service.get_next(
            current_user.id,
            course_code,
            minutes_available=minutes_available,
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.get("/path")
async def get_learning_path(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AdaptiveService, Depends(get_adaptive_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        path = await service.get_path(current_user.id, course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, path.model_dump())
    return body


@router.post("/feedback")
async def record_adaptive_feedback(
    request: Request,
    payload: AdaptiveFeedbackRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AdaptiveService, Depends(get_adaptive_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        result = await service.record_feedback(current_user.id, course_code, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result)
    return body
