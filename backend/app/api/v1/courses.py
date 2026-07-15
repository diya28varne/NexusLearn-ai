"""Course and scene endpoints."""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request

from app.api.responses import success_response
from app.application.use_cases import GetCourseDetail, GetSceneDetail, ListCourses, NotFoundError
from app.core.dependencies import (
    get_current_user,
    get_get_course,
    get_get_scene,
    get_list_courses,
    AuthenticatedUser,
)

router = APIRouter(prefix="/courses", tags=["Courses"])


@router.get("")
async def list_courses(
    request: Request,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[ListCourses, Depends(get_list_courses)],
):
    courses = await use_case.execute()
    body, _ = success_response(request, [c.model_dump() for c in courses])
    return body


@router.get("/{course_code}")
async def get_course(
    request: Request,
    course_code: str,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[GetCourseDetail, Depends(get_get_course)],
):
    try:
        course = await use_case.execute(course_code)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, course.model_dump())
    return body


@router.get("/{course_code}/scenes/{scene_id}")
async def get_scene(
    request: Request,
    course_code: str,
    scene_id: str,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
    use_case: Annotated[GetSceneDetail, Depends(get_get_scene)],
):
    try:
        scene = await use_case.execute(course_code, scene_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    body, _ = success_response(request, scene.model_dump())
    return body
