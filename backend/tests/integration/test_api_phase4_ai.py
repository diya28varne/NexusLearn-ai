"""Phase 4 AI tutor integration tests."""

import pytest


@pytest.mark.asyncio
async def test_ai_chat_flow(client, auth_headers):
    response = await client.post(
        "/api/v1/ai/chat",
        headers=auth_headers,
        json={
            "message": "Explain binary search trees",
            "context": {
                "course_code": "CS301",
                "scene_id": "lecture_hall",
                "lesson_id": "week_1_intro",
            },
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert "reply" in data
    assert len(data["reply"]) > 10


@pytest.mark.asyncio
async def test_generate_and_submit_quiz(client, auth_headers):
    gen = await client.post(
        "/api/v1/ai/generate-quiz",
        headers=auth_headers,
        json={
            "course_code": "CS301",
            "lesson_id": "week_1_intro",
            "question_count": 3,
            "difficulty": "medium",
        },
    )
    assert gen.status_code == 200
    quiz = gen.json()["data"]
    quiz_id = quiz["quiz_id"]
    assert len(quiz["questions"]) >= 1

    first_q = quiz["questions"][0]
    wrong_answer = next(o for o in first_q["options"] if o != "O(log n)")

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
    result = submit.json()["data"]
    assert "score" in result
    assert isinstance(result["weak_topics"], list)
