"""Career & placement endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.responses import success_response
from app.api.v1.career_deps import build_career_service
from app.application.services.career_service import CareerService
from app.application.use_cases import NotFoundError
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.schemas.career import (
    CompanyReadinessSchema,
    MockInterviewCompleteRequestSchema,
    MockInterviewFeedbackSchema,
    MockInterviewStartRequestSchema,
    MockInterviewStartResponseSchema,
    ReadinessDashboardSchema,
    ResumeAnalyzeRequestSchema,
    ResumeAnalyzeResponseSchema,
)

router = APIRouter(prefix="/career", tags=["Career & Placement"])


def get_career_service() -> CareerService:
    return build_career_service()


@router.post("/resume/analyze")
async def analyze_resume(
    request: Request,
    payload: ResumeAnalyzeRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CareerService, Depends(get_career_service)],
):
    try:
        result = await service.analyze_resume(current_user.id, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.get("/readiness")
async def get_readiness(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CareerService, Depends(get_career_service)],
    course_code: str = Query(default="CS301"),
    company: str | None = Query(default=None),
):
    try:
        result = await service.get_readiness_dashboard(
            current_user.id,
            course_code,
            company_key=company,
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body
