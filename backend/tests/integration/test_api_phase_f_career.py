"""Phase F career & placement integration tests."""

import pytest

SAMPLE_RESUME = """
Alex Student
CS301 Data Structures & Algorithms student
Skills: Python, Java, BFS/DFS, binary trees, recursion
Projects: Campus pathfinder app using graph algorithms
Education: B.Tech Computer Science, expected 2027
""" * 3


@pytest.mark.asyncio
async def test_resume_analyze(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.post(
        "/api/v1/career/resume/analyze",
        headers=auth_headers,
        json={
            "resume_text": SAMPLE_RESUME,
            "target_company": "google",
            "course_code": "CS301",
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert 0 <= data["ats_score"] <= 1
    assert data["summary"]
    assert isinstance(data["skill_gaps"], list)


@pytest.mark.asyncio
async def test_readiness_dashboard(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.get(
        "/api/v1/career/readiness?course_code=CS301",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["course_code"] == "CS301"
    assert len(data["companies"]) >= 5
    google = next(c for c in data["companies"] if c["company_key"] == "google")
    assert 0 <= google["readiness_percent"] <= 100
    assert "dsa" in google["breakdown"]


@pytest.mark.asyncio
async def test_readiness_single_company(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.get(
        "/api/v1/career/readiness?course_code=CS301&company=microsoft",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["company_key"] == "microsoft"
    assert "readiness_percent" in data


@pytest.mark.asyncio
async def test_mock_interview_flow(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    start = await client.post(
        "/api/v1/interviews/mock/start",
        headers=auth_headers,
        json={
            "company_key": "google",
            "interview_type": "mixed",
            "course_code": "CS301",
        },
    )
    assert start.status_code == 200
    start_data = start.json()["data"]
    interview_id = start_data["interview_id"]
    assert len(start_data["questions"]) >= 1

    complete = await client.post(
        f"/api/v1/interviews/mock/{interview_id}/complete",
        headers=auth_headers,
        json={
            "answers": [
                {
                    "question_id": q["question_id"],
                    "answer_text": "I would use BFS with a visited set to detect cycles.",
                }
                for q in start_data["questions"]
            ],
        },
    )
    assert complete.status_code == 200
    feedback = complete.json()["data"]
    assert 0 <= feedback["overall_score"] <= 1
    assert feedback["summary"]

    get_fb = await client.get(
        f"/api/v1/interviews/mock/{interview_id}/feedback",
        headers=auth_headers,
    )
    assert get_fb.status_code == 200
    assert get_fb.json()["data"]["interview_id"] == interview_id


@pytest.mark.asyncio
async def test_mock_interview_updates_twin(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    twin_before = await client.get(
        "/api/v1/twin/me?course_code=CS301",
        headers=auth_headers,
    )
    comm_before = twin_before.json()["data"]["dimensions"]["communication_skills"]
    ready_before = twin_before.json()["data"]["dimensions"]["interview_readiness"]

    start = await client.post(
        "/api/v1/interviews/mock/start",
        headers=auth_headers,
        json={"company_key": "amazon", "course_code": "CS301"},
    )
    interview_id = start.json()["data"]["interview_id"]
    questions = start.json()["data"]["questions"]

    await client.post(
        f"/api/v1/interviews/mock/{interview_id}/complete",
        headers=auth_headers,
        json={
            "answers": [
                {"question_id": q["question_id"], "answer_text": "Structured answer with examples."}
                for q in questions
            ],
        },
    )

    twin_after = await client.get(
        "/api/v1/twin/me?course_code=CS301",
        headers=auth_headers,
    )
    comm_after = twin_after.json()["data"]["dimensions"]["communication_skills"]
    ready_after = twin_after.json()["data"]["dimensions"]["interview_readiness"]
    assert comm_after != comm_before or ready_after != ready_before
