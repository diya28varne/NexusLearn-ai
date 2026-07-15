"""Presence metrics for dashboard live counts."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, Request

from app.api.responses import success_response
from app.core.dependencies import AuthenticatedUser, get_current_user
from app.infrastructure.cache.metrics_cache import presence_cache
from app.infrastructure.database.mongodb import get_database
from app.infrastructure.database.repositories.mongo_analytics_repository import MongoAnalyticsRepository
from app.schemas.analytics import OnlineCountSchema

router = APIRouter(prefix="/presence", tags=["Presence"])


@router.get("/online-count")
async def online_count(
    request: Request,
    _: Annotated[AuthenticatedUser, Depends(get_current_user)],
):
    repo = MongoAnalyticsRepository(get_database())

    async def fetch() -> OnlineCountSchema:
        count = await repo.count_students_online(within_minutes=15)
        return OnlineCountSchema(
            count=count,
            cached_at=datetime.now(UTC).isoformat(),
            source="mongodb_last_active",
        )

    data = await presence_cache.get_or_set("online_count", fetch)
    body, _ = success_response(request, data.model_dump())
    return body
