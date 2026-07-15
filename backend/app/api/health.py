"""Health and readiness probes for load balancers and Kubernetes."""

from __future__ import annotations

from datetime import UTC, datetime

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse

from app.api.responses import error_response, success_response
from app.core.config import Settings, get_settings
from app.core.dependencies import attach_request_id
from app.infrastructure.database.mongodb import get_database

router = APIRouter(tags=["Health"])


@router.get("/health")
async def health_check(
    request: Request,
    _: str = Depends(attach_request_id),
    settings: Settings = Depends(get_settings),
):
    body, _ = success_response(
        request,
        {
            "status": "healthy",
            "environment": settings.environment,
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )
    return body


@router.get("/ready")
async def readiness_check(
    request: Request,
    _: str = Depends(attach_request_id),
    settings: Settings = Depends(get_settings),
):
    try:
        db = get_database()
        await db.command("ping")
    except Exception as exc:
        body, code = error_response(request, f"Database unavailable: {exc}", status.HTTP_503_SERVICE_UNAVAILABLE)
        return JSONResponse(content=body, status_code=code)

    body, _ = success_response(
        request,
        {
            "status": "ready",
            "environment": settings.environment,
            "timestamp": datetime.now(UTC).isoformat(),
        },
    )
    return body
