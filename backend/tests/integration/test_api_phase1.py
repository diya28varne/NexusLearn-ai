"""Integration tests for Phase 1 API endpoints.

Requires MongoDB running locally on mongodb://localhost:27017
or set MONGODB_URI before running tests.
"""

import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["status"] == "healthy"


@pytest.mark.asyncio
async def test_list_courses_requires_auth(client):
    response = await client.get("/api/v1/courses")
    assert response.status_code == 401


@pytest.mark.asyncio
async def test_user_me_and_courses_flow(client, auth_headers):
    me_response = await client.get("/api/v1/users/me", headers=auth_headers)
    assert me_response.status_code == 200
    me_body = me_response.json()
    assert me_body["success"] is True
    assert me_body["data"]["role"] == "student"

    courses_response = await client.get("/api/v1/courses", headers=auth_headers)
    assert courses_response.status_code == 200
    courses = courses_response.json()["data"]
    assert isinstance(courses, list)
    assert len(courses) >= 1
    assert courses[0]["code"] in {"CS301", "PH201", "NT401"}


@pytest.mark.asyncio
async def test_create_session_flow(client, auth_headers):
    scene_response = await client.get("/api/v1/courses/CS301/scenes/tech_lab", headers=auth_headers)
    assert scene_response.status_code == 200

    create_response = await client.post(
        "/api/v1/sessions",
        headers=auth_headers,
        json={"course_code": "CS301", "scene_id": "tech_lab", "platform": "quest"},
    )
    assert create_response.status_code == 201
    session_data = create_response.json()["data"]
    assert session_data["unity_scene_name"] == "TechLab"
    assert session_data["session_token"]

    session_id = session_data["session_id"]
    heartbeat = await client.patch(
        f"/api/v1/sessions/{session_id}/heartbeat",
        headers=auth_headers,
    )
    assert heartbeat.status_code == 200

    end = await client.post(f"/api/v1/sessions/{session_id}/end", headers=auth_headers)
    assert end.status_code == 200
    assert end.json()["data"]["status"] == "completed"

    active = await client.get("/api/v1/sessions/active", headers=auth_headers)
    assert active.status_code == 200
    assert "total_active" in active.json()["data"]
