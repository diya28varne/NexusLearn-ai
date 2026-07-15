"""Digital Twin endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.responses import success_response
from app.application.services.twin_service import TwinService
from app.api.v1.deps import build_twin_service
from app.application.use_cases import NotFoundError
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.schemas.twin import SetCareerGoalRequestSchema

router = APIRouter(prefix="/twin", tags=["Digital Twin"])


def get_twin_service() -> TwinService:
    return build_twin_service()


@router.get("/me")
async def get_my_twin(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[TwinService, Depends(get_twin_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        twin = await service.get_twin(current_user.id, course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, twin.model_dump())
    return body


@router.get("/me/history")
async def get_my_twin_history(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[TwinService, Depends(get_twin_service)],
    course_code: Annotated[str, Query()] = "CS301",
    days: Annotated[int, Query(ge=1, le=90)] = 30,
):
    try:
        history = await service.get_history(current_user.id, course_code, days=days)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, history.model_dump())
    return body


@router.get("/me/topics")
async def get_my_twin_topics(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[TwinService, Depends(get_twin_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        topics = await service.get_topics(current_user.id, course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, topics.model_dump())
    return body


@router.post("/me/goal")
async def set_my_career_goal(
    request: Request,
    payload: SetCareerGoalRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[TwinService, Depends(get_twin_service)],
    course_code: Annotated[str, Query()] = "CS301",
):
    try:
        twin = await service.set_career_goal(current_user.id, course_code, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, twin.model_dump())
    return body
