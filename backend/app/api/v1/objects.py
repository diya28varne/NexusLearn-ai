"""Interactive educational object endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.api.responses import success_response
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_object_repository import MongoInteractiveObjectRepository
from app.schemas.objects import InteractiveObjectListSchema, InteractiveObjectSchema

router = APIRouter(prefix="/objects", tags=["Interactive Objects"])


def get_object_repo() -> MongoInteractiveObjectRepository:
    return MongoInteractiveObjectRepository(get_database())


@router.get("")
async def list_objects(
    request: Request,
    course_code: Annotated[str, Query()],
    scene_id: Annotated[str, Query()],
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[MongoInteractiveObjectRepository, Depends(get_object_repo)],
):
    items = await repo.list_by_scene(course_code, scene_id)
    body, _ = success_response(request, InteractiveObjectListSchema(items=items).model_dump())
    return body


@router.get("/{object_id}")
async def get_object(
    request: Request,
    object_id: str,
    scene_id: Annotated[str, Query()],
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    repo: Annotated[MongoInteractiveObjectRepository, Depends(get_object_repo)],
):
    obj = await repo.get_by_object_id(object_id, scene_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Object not found")
    body, _ = success_response(request, InteractiveObjectSchema(**obj).model_dump())
    return body
