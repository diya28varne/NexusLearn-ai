"""Async MongoDB client and index management."""

from __future__ import annotations

import logging

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.core.config import Settings

logger = logging.getLogger(__name__)

_client: AsyncIOMotorClient | None = None
_database: AsyncIOMotorDatabase | None = None


async def connect_to_mongo(settings: Settings) -> AsyncIOMotorDatabase:
    """Connect to MongoDB and ensure indexes exist."""
    global _client, _database

    _client = AsyncIOMotorClient(settings.mongodb_uri)
    _database = _client[settings.mongodb_db_name]

    await _ensure_indexes(_database)
    logger.info("Connected to MongoDB database: %s", settings.mongodb_db_name)
    return _database


async def close_mongo_connection() -> None:
    """Close the MongoDB client connection."""
    global _client, _database

    if _client is not None:
        _client.close()
        _client = None
        _database = None
        logger.info("MongoDB connection closed")


def get_database() -> AsyncIOMotorDatabase:
    if _database is None:
        raise RuntimeError("MongoDB is not connected. Call connect_to_mongo first.")
    return _database


async def _ensure_indexes(db: AsyncIOMotorDatabase) -> None:
    await db.users.create_index("firebase_uid", unique=True)
    await db.users.create_index("enrolled_courses")
    await db.users.create_index([("last_active_at", -1)])

    await db.courses.create_index("code", unique=True)

    await db.sessions.create_index("session_token", unique=True)
    await db.sessions.create_index([("user_id", 1), ("started_at", -1)])
    await db.sessions.create_index([("status", 1), ("scene_id", 1)])

    await db.media_assets.create_index([("course_id", 1), ("lesson_id", 1)])
    await db.whiteboard_states.create_index("session_id", unique=True)

    await db.ai_interaction_logs.create_index([("created_at", -1)])
    await db.ai_interaction_logs.create_index([("user_id", 1), ("created_at", -1)])
    await db.weak_areas.create_index([("user_id", 1), ("course_id", 1), ("topic", 1)], unique=True)
    await db.generated_quizzes.create_index("quiz_id", unique=True)
    await db.quiz_results.create_index([("user_id", 1), ("taken_at", -1)])

    await db.interactive_objects.create_index([("object_id", 1), ("scene_id", 1)], unique=True)
    await db.interactive_objects.create_index([("course_id", 1), ("scene_id", 1)])

    await db.analytics_daily.create_index("date", unique=True)
    await db.weak_areas.create_index([("user_id", 1), ("course_id", 1)])

    await db.digital_twins.create_index([("user_id", 1), ("course_id", 1)], unique=True)
    await db.twin_snapshots.create_index([("user_id", 1), ("course_id", 1), ("date", -1)])
    await db.twin_events.create_index([("user_id", 1), ("course_id", 1), ("created_at", -1)])

    await db.knowledge_nodes.create_index([("course_id", 1), ("node_key", 1)], unique=True)
    await db.knowledge_nodes.create_index([("course_id", 1), ("order", 1)])
    await db.adaptive_recommendations.create_index([("user_id", 1), ("created_at", -1)])

    await db.library_documents.create_index([("course_id", 1), ("uploaded_at", -1)])
    await db.library_documents.create_index([("user_id", 1), ("uploaded_at", -1)])

    await db.code_submissions.create_index([("user_id", 1), ("created_at", -1)])
