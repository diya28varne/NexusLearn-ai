"""User profile endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.api.responses import success_response
from app.application.use_cases import NotFoundError, UpdateCurrentUser
from app.core.dependencies import AuthenticatedUser, get_current_user, get_update_user
from app.schemas import UserUpdateSchema

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me")
async def get_current_user_profile(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
):
    body, _ = success_response(request, current_user.profile.model_dump())
    return body


@router.patch("/me")
async def update_current_user_profile(
    request: Request,
    payload: UserUpdateSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[UpdateCurrentUser, Depends(get_update_user)],
):
    try:
        data = await use_case.execute(current_user.id, payload)
    except NotFoundError as exc:
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, data.model_dump())
    return body
