"""Mock interview endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.responses import success_response
from app.api.v1.career_deps import build_career_service
from app.application.services.career_service import CareerService
from app.application.use_cases import NotFoundError
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.schemas.career import (
    MockInterviewCompleteRequestSchema,
    MockInterviewFeedbackSchema,
    MockInterviewStartRequestSchema,
    MockInterviewStartResponseSchema,
)

router = APIRouter(prefix="/interviews", tags=["Mock Interviews"])


def get_career_service() -> CareerService:
    return build_career_service()


@router.post("/mock/start")
async def start_mock_interview(
    request: Request,
    payload: MockInterviewStartRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CareerService, Depends(get_career_service)],
):
    try:
        result = await service.start_mock_interview(current_user.id, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.post("/mock/{interview_id}/complete")
async def complete_mock_interview(
    interview_id: str,
    request: Request,
    payload: MockInterviewCompleteRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CareerService, Depends(get_career_service)],
):
    try:
        result = await service.complete_mock_interview(
            current_user.id, interview_id, payload
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.get("/mock/{interview_id}/feedback")
async def get_mock_feedback(
    interview_id: str,
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CareerService, Depends(get_career_service)],
):
    try:
        result = await service.get_mock_feedback(current_user.id, interview_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body
