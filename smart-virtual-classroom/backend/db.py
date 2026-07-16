"""MongoDB connection helper."""

from __future__ import annotations

import os
from functools import lru_cache
from typing import Any

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database

load_dotenv()

_client: MongoClient | None = None


def get_mongodb_uri() -> str:
    return os.getenv("MONGODB_URI", "mongodb://localhost:27017")


def get_db_name() -> str:
    return os.getenv("MONGODB_DB_NAME", "smart_virtual_classroom")


@lru_cache(maxsize=1)
def get_client() -> MongoClient:
    global _client
    if _client is None:
        _client = MongoClient(get_mongodb_uri(), serverSelectionTimeoutMS=3000)
    return _client


def get_db() -> Database:
    return get_client()[get_db_name()]


def get_collection(name: str) -> Collection:
    return get_db()[name]


def ping_db() -> dict[str, Any]:
    """Check MongoDB connectivity; returns status dict."""
    try:
        get_client().admin.command("ping")
        return {"connected": True, "database": get_db_name()}
    except Exception as exc:  # noqa: BLE001
        return {"connected": False, "error": str(exc)}


def close_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
    get_client.cache_clear()
