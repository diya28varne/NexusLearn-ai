"""Phase 5 interactive objects integration tests."""

import pytest


@pytest.mark.asyncio
async def test_list_tech_lab_objects(client, auth_headers):
    response = await client.get(
        "/api/v1/objects?course_code=CS301&scene_id=tech_lab",
        headers=auth_headers,
    )
    assert response.status_code == 200
    items = response.json()["data"]["items"]
    assert len(items) >= 5
    assert any(o["object_id"] == "cpu_chip_01" for o in items)


@pytest.mark.asyncio
async def test_explain_object(client, auth_headers):
    session = await client.post(
        "/api/v1/sessions",
        headers=auth_headers,
        json={"course_code": "CS301", "scene_id": "tech_lab", "platform": "desktop"},
    )
    session_id = session.json()["data"]["session_id"]

    response = await client.post(
        "/api/v1/ai/explain-object",
        headers=auth_headers,
        json={
            "object_id": "cpu_chip_01",
            "scene_id": "tech_lab",
            "session_id": session_id,
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert "explanation" in data
    assert len(data["explanation"]) > 10
