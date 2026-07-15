"""Analytics dashboard endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.responses import success_response
from app.application.services.analytics_service import AnalyticsService
from app.application.use_cases import GetSceneDetail, NotFoundError
from app.core.dependencies import AuthenticatedUser, get_current_user, get_get_scene
from app.api.v1.deps import build_twin_service
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_ai_repository import MongoAILogRepository
from app.infrastructure.database.repositories.mongo_analytics_repository import MongoAnalyticsRepository
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_session_repository import MongoSessionRepository

router = APIRouter(prefix="/analytics", tags=["Analytics"])


def get_analytics_service(
    get_scene: Annotated[GetSceneDetail, Depends(get_get_scene)],
) -> AnalyticsService:
    db = get_database()
    return AnalyticsService(
        analytics_repo=MongoAnalyticsRepository(db),
        session_repo=MongoSessionRepository(db),
        ai_log_repo=MongoAILogRepository(db),
        course_repo=MongoCourseRepository(db),
        get_scene=get_scene,
        twin_service=build_twin_service(),
    )


@router.get("/overview")
async def analytics_overview(
    request: Request,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AnalyticsService, Depends(get_analytics_service)],
):
    overview = await service.get_overview()
    body, _ = success_response(request, overview.model_dump())
    return body


@router.get("/ai/performance")
async def ai_performance(
    request: Request,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AnalyticsService, Depends(get_analytics_service)],
    hours: Annotated[int, Query(ge=1, le=168)] = 24,
):
    performance = await service.get_ai_performance(hours=hours)
    body, _ = success_response(request, performance.model_dump())
    return body


@router.get("/courses/{course_code}")
async def course_analytics(
    request: Request,
    course_code: str,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AnalyticsService, Depends(get_analytics_service)],
):
    try:
        data = await service.get_course_analytics(course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, data.model_dump())
    return body


@router.get("/progress/me")
async def my_progress(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[AnalyticsService, Depends(get_analytics_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        progress = await service.get_student_progress(current_user.id, course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, progress.model_dump())
    return body
