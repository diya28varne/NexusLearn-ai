"""FastAPI dependency injection."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Annotated, Any
from uuid import uuid4

from fastapi import Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.application.use_cases import (
    CreateSession,
    EndSession,
    GetActiveSessions,
    GetCourseDetail,
    GetOrCreateCurrentUser,
    GetSceneDetail,
    HeartbeatSession,
    ListCourses,
    UpdateCurrentUser,
)
from app.core.config import Settings, get_settings
from app.domain.repositories import CourseRepository, SessionRepository, UserRepository
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_session_repository import MongoSessionRepository
from app.infrastructure.database.repositories.mongo_user_repository import MongoUserRepository
from app.infrastructure.firebase.auth import init_firebase, verify_firebase_token
from app.schemas import UserResponse

bearer_scheme = HTTPBearer(auto_error=False)


@dataclass
class AuthenticatedUser:
    id: str
    firebase_uid: str
    claims: dict[str, Any]
    profile: UserResponse


def get_user_repository() -> UserRepository:
    return MongoUserRepository(get_database())


def get_course_repository() -> CourseRepository:
    return MongoCourseRepository(get_database())


def get_session_repository() -> SessionRepository:
    return MongoSessionRepository(get_database())


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    settings: Annotated[Settings, Depends(get_settings)],
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> AuthenticatedUser:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing authentication token",
        )

    init_firebase(settings)
    try:
        claims = verify_firebase_token(credentials.credentials, settings)
    except PermissionError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    uid = claims.get("uid")
    if not uid:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token claims")

    get_or_create = GetOrCreateCurrentUser(user_repo, get_course_repository())
    user_response = await get_or_create.execute(claims)

    return AuthenticatedUser(
        id=user_response.id,
        firebase_uid=uid,
        claims=claims,
        profile=user_response,
    )


async def attach_request_id(
    request: Request,
    x_request_id: Annotated[str | None, Header()] = None,
) -> str:
    request_id = x_request_id or str(uuid4())
    request.state.request_id = request_id
    return request_id


def get_list_courses(repo: Annotated[CourseRepository, Depends(get_course_repository)]) -> ListCourses:
    return ListCourses(repo)


def get_get_course(repo: Annotated[CourseRepository, Depends(get_course_repository)]) -> GetCourseDetail:
    return GetCourseDetail(repo)


def get_get_scene(
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    session_repo: Annotated[SessionRepository, Depends(get_session_repository)],
) -> GetSceneDetail:
    return GetSceneDetail(course_repo, session_repo)


def get_create_session(
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
    course_repo: Annotated[CourseRepository, Depends(get_course_repository)],
    session_repo: Annotated[SessionRepository, Depends(get_session_repository)],
    settings: Annotated[Settings, Depends(get_settings)],
) -> CreateSession:
    return CreateSession(user_repo, course_repo, session_repo, settings)


def get_heartbeat_session(
    session_repo: Annotated[SessionRepository, Depends(get_session_repository)],
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> HeartbeatSession:
    return HeartbeatSession(session_repo, user_repo)


def get_end_session(
    session_repo: Annotated[SessionRepository, Depends(get_session_repository)],
) -> EndSession:
    return EndSession(session_repo)


def provide_active_sessions(
    session_repo: Annotated[SessionRepository, Depends(get_session_repository)],
) -> GetActiveSessions:
    return GetActiveSessions(session_repo)


def get_update_user(
    user_repo: Annotated[UserRepository, Depends(get_user_repository)],
) -> UpdateCurrentUser:
    return UpdateCurrentUser(user_repo)
