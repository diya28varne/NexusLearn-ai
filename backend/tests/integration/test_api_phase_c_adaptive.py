"""Phase C adaptive learning integration tests."""

from datetime import UTC, datetime

import pytest

import app.infrastructure.database.mongodb as mongodb_module


@pytest.mark.asyncio
async def test_adaptive_next_returns_recommendation(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.get(
        "/api/v1/adaptive/next?course_code=CS301&minutes_available=60",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["course_code"] == "CS301"
    assert "primary" in data
    assert data["primary"]["title"]
    assert data["primary"]["reason"]
    assert data["learning_style"] in {"visual", "auditory", "practical", "reading", "kinesthetic"}


@pytest.mark.asyncio
async def test_adaptive_next_prioritizes_weak_topics(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    db = mongodb_module.get_database()
    user = await db.users.find_one({"firebase_uid": "dev-user-001"})
    course = await db.courses.find_one({"code": "CS301"})
    now = datetime.now(UTC)

    await db.digital_twins.update_one(
        {"user_id": user["_id"], "course_id": course["_id"]},
        {
            "$set": {
                "user_id": user["_id"],
                "course_id": course["_id"],
                "version": 1,
                "updated_at": now,
                "topic_mastery": {
                    "Graph Traversal": {"score": 0.42, "error_count": 3, "last_seen": now},
                    "Binary Search Trees": {"score": 0.88, "error_count": 0, "last_seen": now},
                    "Recursion": {"score": 0.55, "error_count": 1, "last_seen": now},
                },
                "dimensions": {
                    "learning_speed": 0.62,
                    "focus_level": 0.71,
                    "memory_retention": 0.55,
                    "confidence_level": 0.48,
                    "attendance_rate": 0.88,
                    "coding_ability": 0.35,
                    "communication_skills": 0.40,
                    "interview_readiness": 0.52,
                    "career_goal": "",
                    "learning_style": "visual",
                },
                "inferred_signals": {
                    "prefers_voice": False,
                    "avg_session_minutes": 38,
                    "peak_focus_hour_utc": 14,
                },
            }
        },
        upsert=True,
    )

    response = await client.get(
        "/api/v1/adaptive/next?course_code=CS301",
        headers=auth_headers,
    )
    data = response.json()["data"]
    assert "Graph" in data["primary"]["title"]
    assert data["primary"]["priority"] in {"critical", "recommended"}


@pytest.mark.asyncio
async def test_adaptive_path(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.get(
        "/api/v1/adaptive/path?course_code=CS301",
        headers=auth_headers,
    )
    assert response.status_code == 200
    nodes = response.json()["data"]["nodes"]
    assert len(nodes) >= 5
    statuses = {n["status"] for n in nodes}
    assert "locked" in statuses or "available" in statuses


@pytest.mark.asyncio
async def test_adaptive_feedback(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.post(
        "/api/v1/adaptive/feedback?course_code=CS301",
        headers=auth_headers,
        json={
            "resource_id": "tech_lab_graph_revision",
            "node_key": "graph_traversal_revision",
            "accepted": True,
        },
    )
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "recorded"
