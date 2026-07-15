"""Main Tower subject roadmap integration tests."""

import pytest


@pytest.mark.asyncio
async def test_main_tower_roadmaps_all_subjects(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.get(
        "/api/v1/campus/roadmaps?course_code=CS301",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["hub_scene"] == "main_tower"
    assert len(data["subjects"]) == 6
    keys = {s["subject_key"] for s in data["subjects"]}
    assert keys == {"dsa", "os", "cn", "dbms", "sql", "aptitude"}


@pytest.mark.asyncio
async def test_main_tower_roadmap_single_subject(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.get(
        "/api/v1/campus/roadmaps?course_code=CS301&subject=dsa",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["subject_key"] == "dsa"
    assert len(data["steps"]) >= 5
    assert data["recommended_next"]
