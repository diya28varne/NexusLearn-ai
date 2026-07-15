"""API v1 router aggregation."""

from fastapi import APIRouter

from app.api.v1 import adaptive, ai, analytics, campus, career, code, courses, interviews, library, media, objects, presence, quizzes, sessions, twin, users, whiteboard

api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(courses.router)
api_router.include_router(sessions.router)
api_router.include_router(media.router)
api_router.include_router(whiteboard.router)
api_router.include_router(ai.router)
api_router.include_router(quizzes.router)
api_router.include_router(objects.router)
api_router.include_router(analytics.router)
api_router.include_router(presence.router)
api_router.include_router(twin.router)
api_router.include_router(adaptive.router)
api_router.include_router(campus.router)
api_router.include_router(library.router)
api_router.include_router(code.router)
api_router.include_router(career.router)
api_router.include_router(interviews.router)
