"""Shared pytest fixtures with in-memory MongoDB."""

from __future__ import annotations

import os

import pytest
from httpx import ASGITransport, AsyncClient
from mongomock_motor import AsyncMongoMockClient

os.environ.setdefault("ENVIRONMENT", "development")
os.environ.setdefault("DEV_AUTH_BYPASS", "true")
os.environ.setdefault("MONGODB_URI", "mongodb://localhost:27017")
os.environ.setdefault("MONGODB_DB_NAME", "smart_virtual_classroom_test")
os.environ.setdefault("JWT_SECRET", "test-secret-key")

import app.infrastructure.database.mongodb as mongodb_module
from app.core.config import get_settings

_original_connect = mongodb_module.connect_to_mongo


async def _mock_connect(settings):
    client = AsyncMongoMockClient()
    db = client[settings.mongodb_db_name]
    await mongodb_module._ensure_indexes(db)
    mongodb_module._client = client
    mongodb_module._database = db
    return db


mongodb_module.connect_to_mongo = _mock_connect

from app.main import app


@pytest.fixture(scope="session", autouse=True)
def _clear_settings_cache():
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


@pytest.fixture
async def client():
    settings = get_settings()
    await mongodb_module.connect_to_mongo(settings)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac
    await mongodb_module.close_mongo_connection()


@pytest.fixture
def auth_headers():
    return {"Authorization": "Bearer dev-token"}
