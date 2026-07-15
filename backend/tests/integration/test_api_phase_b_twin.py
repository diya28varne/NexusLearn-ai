"""Phase B Digital Twin integration tests."""

import pytest


@pytest.mark.asyncio
async def test_get_twin_creates_default(client, auth_headers):
    response = await client.get(
        "/api/v1/twin/me?course_code=CS301",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["course_code"] == "CS301"
    assert "dimensions" in data
    assert "topic_mastery" in data
    assert 0 <= data["knowledge_score"] <= 1


@pytest.mark.asyncio
async def test_twin_history(client, auth_headers):
    response = await client.get(
        "/api/v1/twin/me/history?course_code=CS301&days=7",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["course_code"] == "CS301"
    assert isinstance(data["snapshots"], list)


@pytest.mark.asyncio
async def test_set_career_goal(client, auth_headers):
    response = await client.post(
        "/api/v1/twin/me/goal?course_code=CS301",
        headers=auth_headers,
        json={"career_goal": "amazon_sde"},
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["dimensions"]["career_goal"] == "amazon_sde"


@pytest.mark.asyncio
async def test_quiz_submit_updates_twin(client, auth_headers):
    gen = await client.post(
        "/api/v1/ai/generate-quiz",
        headers=auth_headers,
        json={
            "course_code": "CS301",
            "lesson_id": "week_1_intro",
            "question_count": 2,
            "difficulty": "medium",
        },
    )
    assert gen.status_code == 200
    quiz = gen.json()["data"]
    quiz_id = quiz["quiz_id"]

    submit = await client.post(
        f"/api/v1/quizzes/{quiz_id}/submit",
        headers=auth_headers,
        json={
            "answers": [
                {"question_id": q["question_id"], "selected": q["options"][0]}
                for q in quiz["questions"]
            ]
        },
    )
    assert submit.status_code == 200

    twin = await client.get(
        "/api/v1/twin/me/topics?course_code=CS301",
        headers=auth_headers,
    )
    assert twin.status_code == 200
    topics = twin.json()["data"]["topic_mastery"]
    assert len(topics) >= 1

    history = await client.get(
        "/api/v1/twin/me/history?course_code=CS301&days=1",
        headers=auth_headers,
    )
    assert history.status_code == 200
    assert len(history.json()["data"]["snapshots"]) >= 1
