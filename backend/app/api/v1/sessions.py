"""VR session lifecycle endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.api.responses import success_response
from app.application.use_cases import (
    CreateSession,
    EndSession,
    ForbiddenError,
    GetActiveSessions,
    HeartbeatSession,
    NotFoundError,
    ValidationError,
)
from app.core.dependencies import (
    AuthenticatedUser,
    get_create_session,
    get_current_user,
    get_end_session,
    get_heartbeat_session,
    provide_active_sessions,
)
from app.schemas import CreateSessionSchema

router = APIRouter(prefix="/sessions", tags=["Sessions"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_session(
    request: Request,
    payload: CreateSessionSchema,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[CreateSession, Depends(get_create_session)],
):
    try:
        session = await use_case.execute(current_user.id, payload)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    body, _ = success_response(request, session.model_dump(mode="json"), status_code=201)
    return body


@router.patch("/{session_id}/heartbeat")
async def heartbeat_session(
    request: Request,
    session_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[HeartbeatSession, Depends(get_heartbeat_session)],
):
    try:
        session = await use_case.execute(session_id, current_user.id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ForbiddenError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    body, _ = success_response(request, session.model_dump(mode="json"))
    return body


@router.post("/{session_id}/end")
async def end_session(
    request: Request,
    session_id: str,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[EndSession, Depends(get_end_session)],
):
    try:
        session = await use_case.execute(session_id, current_user.id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ForbiddenError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc

    body, _ = success_response(request, session.model_dump(mode="json"))
    return body


@router.get("/active")
async def list_active_sessions(
    request: Request,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[GetActiveSessions, Depends(provide_active_sessions)],
):
    data = await use_case.execute()
    body, _ = success_response(request, data.model_dump())
    return body
