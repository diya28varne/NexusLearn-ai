"""Main Tower campus endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.responses import success_response
from app.application.services.campus_service import CampusService
from app.application.use_cases import NotFoundError
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_course_repository import MongoCourseRepository
from app.infrastructure.database.repositories.mongo_twin_repository import MongoTwinRepository

router = APIRouter(prefix="/campus", tags=["Campus Hub"])


def get_campus_service() -> CampusService:
    db = get_database()
    return CampusService(
        course_repo=MongoCourseRepository(db),
        twin_repo=MongoTwinRepository(db),
    )


@router.get("/roadmaps")
async def get_subject_roadmaps(
    request: Request,
    current_user: Annotated[AuthenticatedUser, Depends(get_current_user)],
    service: Annotated[CampusService, Depends(get_campus_service)],
    course_code: str = Query(default="CS301"),
    subject: str | None = Query(default=None, description="dsa, os, cn, dbms, sql, aptitude"),
):
    try:
        result = await service.get_main_tower_roadmaps(
            current_user.id,
            course_code,
            subject_key=subject,
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, result.model_dump())
    return body
