"""Course media asset endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.responses import success_response
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_media_repository import MongoMediaRepository
from app.schemas.media import MediaAssetSchema, MediaListSchema

router = APIRouter(prefix="/media", tags=["Media"])


def get_media_repo() -> MongoMediaRepository:
    return MongoMediaRepository(get_database())


@router.get("")
async def list_media(
    request: Request,
    course_code: Annotated[str, Query()],
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[MongoMediaRepository, Depends(get_media_repo)],
    lesson_id: Annotated[str | None, Query()] = None,
):
    items = await repo.list_by_course(course_code, lesson_id)
    body, _ = success_response(request, MediaListSchema(items=items).model_dump())
    return body


@router.get("/{media_id}")
async def get_media(
    request: Request,
    media_id: str,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[MongoMediaRepository, Depends(get_media_repo)],
):
    asset = await repo.get_by_id(media_id)
    if not asset:
        raise HTTPException(status_code=404, detail="Media not found")
    body, _ = success_response(request, MediaAssetSchema(**asset).model_dump())
    return body
