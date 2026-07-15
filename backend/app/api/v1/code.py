"""Coding playground endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.responses import success_response
from app.api.v1.code_deps import build_code_service
from app.application.services.code_service import CodePlaygroundService
from app.application.use_cases import NotFoundError
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.schemas.code import CodeReviewRequestSchema, CodeRunRequestSchema

router = APIRouter(prefix="/code", tags=["Coding Playground"])


def get_code_service() -> CodePlaygroundService:
    return build_code_service()


@router.post("/run")
async def run_code(
    request: Request,
    payload: CodeRunRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CodePlaygroundService, Depends(get_code_service)],
):
    try:
        result = await service.run(current_user.id, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.post("/review")
async def review_code(
    request: Request,
    payload: CodeReviewRequestSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CodePlaygroundService, Depends(get_code_service)],
):
    try:
        result = await service.review(current_user.id, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body


@router.get("/submissions/me")
async def my_submissions(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CodePlaygroundService, Depends(get_code_service)],
):
    submissions = await service.list_submissions(current_user.id)
    body, _ = success_response(request, [s.model_dump() for s in submissions])
    return body
