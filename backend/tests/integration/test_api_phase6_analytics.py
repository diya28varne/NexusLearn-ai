"""Phase 6 analytics and presence integration tests."""

import pytest


@pytest.mark.asyncio
async def test_analytics_overview(client, auth_headers):
    response = await client.get("/api/v1/analytics/overview", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()["data"]
    assert "students_online" in data
    assert "active_sessions" in data
    assert "ai_queries_today" in data
    assert data["ai_avg_latency_seconds"] >= 0


@pytest.mark.asyncio
async def test_ai_performance(client, auth_headers):
    response = await client.get("/api/v1/analytics/ai/performance?hours=24", headers=auth_headers)
    assert response.status_code == 200
    points = response.json()["data"]["points"]
    assert isinstance(points, list)


@pytest.mark.asyncio
async def test_course_analytics(client, auth_headers):
    response = await client.get("/api/v1/analytics/courses/CS301", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["course_code"] == "CS301"
    assert len(data["scenes"]) >= 2


@pytest.mark.asyncio
async def test_student_progress(client, auth_headers):
    response = await client.get(
        "/api/v1/analytics/progress/me?course_code=CS301",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["course_code"] == "CS301"
    assert "weak_areas" in data
    assert "recommendations" in data


@pytest.mark.asyncio
async def test_presence_online_count(client, auth_headers):
    response = await client.get("/api/v1/presence/online-count", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()["data"]
    assert "count" in data
    assert data["count"] >= 0
