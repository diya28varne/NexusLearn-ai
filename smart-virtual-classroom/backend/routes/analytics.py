"""Analytics routes."""

from __future__ import annotations

from fastapi import APIRouter

from models.student import ActivityLogRequest, StudentAnalytics
from services.analytics_service import analytics_service

router = APIRouter()


@router.post("/activity")
async def log_activity(body: ActivityLogRequest):
    """Log daily study activity for a student."""
    return analytics_service.log_activity(body)


@router.get("/{student_id}", response_model=StudentAnalytics)
async def get_analytics(student_id: str) -> StudentAnalytics:
    """Return skill scores, weekly activity, quiz history, and recommendations."""
    return analytics_service.get_student_analytics(student_id)
