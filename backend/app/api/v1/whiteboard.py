"""Whiteboard sync endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.responses import success_response
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_whiteboard_repository import MongoWhiteboardRepository
from app.schemas.whiteboard import WhiteboardStateSchema, WhiteboardUpdateSchema

router = APIRouter(prefix="/whiteboard", tags=["Whiteboard"])


def get_whiteboard_repo() -> MongoWhiteboardRepository:
    return MongoWhiteboardRepository(get_database())


@router.get("/{session_id}/state")
async def get_whiteboard_state(
    request: Request,
    session_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[MongoWhiteboardRepository, Depends(get_whiteboard_repo)],
):
    if not await repo.session_exists(session_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not allowed to access this whiteboard")

    state = await repo.get_state(session_id)
    if state is None:
        state = {"session_id": session_id, "strokes": [], "updated_at": None}

    body, _ = success_response(request, WhiteboardStateSchema(**state).model_dump())
    return body


@router.put("/{session_id}/state")
async def update_whiteboard_state(
    request: Request,
    session_id: str,
    payload: WhiteboardUpdateSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[MongoWhiteboardRepository, Depends(get_whiteboard_repo)],
):
    if not await repo.session_exists(session_id, current_user.id):
        raise HTTPException(status_code=403, detail="Not allowed to update this whiteboard")

    strokes = [stroke.model_dump() for stroke in payload.strokes]
    state = await repo.save_state(session_id, strokes)
    body, _ = success_response(request, WhiteboardStateSchema(**state).model_dump())
    return body
