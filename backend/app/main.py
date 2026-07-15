"""FastAPI application entry point."""

from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from prometheus_client import CONTENT_TYPE_LATEST, generate_latest
from starlette.requests import Request

from app.api.health import router as health_router
from app.api.responses import error_response
from app.api.v1.router import api_router
from app.application.use_cases import ForbiddenError, NotFoundError, ValidationError
from app.core.config import Settings, get_settings
from app.core.logging import setup_logging
from app.infrastructure.database.mongodb import close_mongo_connection, connect_to_mongo
from app.infrastructure.firebase.auth import init_firebase
from app.middleware.security import SecurityHeadersMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    settings = get_settings()
    init_firebase(settings)
    await connect_to_mongo(settings)
    yield
    await close_mongo_connection()


def create_app() -> FastAPI:
    settings = get_settings()
    docs_url = "/docs" if settings.enable_api_docs and not settings.is_production else None
    redoc_url = "/redoc" if settings.enable_api_docs and not settings.is_production else None

    app = FastAPI(
        title="Smart Virtual Classroom API",
        description="AI-Powered Smart Virtual Classroom backend",
        version="1.0.0",
        lifespan=lifespan,
        docs_url=docs_url,
        redoc_url=redoc_url,
    )

    app.add_middleware(SecurityHeadersMiddleware, settings=settings)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type", "Accept", "X-Request-ID"],
    )

    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError):
        body, code = error_response(request, str(exc), 404)
        return JSONResponse(content=body, status_code=code)

    @app.exception_handler(ValidationError)
    async def validation_handler(request: Request, exc: ValidationError):
        body, code = error_response(request, str(exc), 400)
        return JSONResponse(content=body, status_code=code)

    @app.exception_handler(ForbiddenError)
    async def forbidden_handler(request: Request, exc: ForbiddenError):
        body, code = error_response(request, str(exc), 403)
        return JSONResponse(content=body, status_code=code)

    app.include_router(health_router)

    if settings.enable_metrics:
        try:
            from prometheus_fastapi_instrumentator import Instrumentator

            Instrumentator(
                should_group_status_codes=True,
                should_ignore_untemplated=True,
                excluded_handlers=["/metrics", "/health", "/ready"],
            ).instrument(app).expose(app, endpoint="/metrics", include_in_schema=False)
        except ImportError:
            @app.get("/metrics", include_in_schema=False)
            async def metrics_fallback():
                return PlainTextResponse(generate_latest(), media_type=CONTENT_TYPE_LATEST)

    app.include_router(api_router, prefix=settings.api_v1_prefix)

    static_dir = Path(__file__).resolve().parent.parent / "static"
    if static_dir.is_dir():
        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    return app


app = create_app()
