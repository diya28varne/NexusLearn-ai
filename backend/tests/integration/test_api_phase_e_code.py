"""Phase E coding playground integration tests."""

import pytest


PYTHON_HELLO = 'print("hello playground")'


@pytest.mark.asyncio
async def test_code_run_python(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.post(
        "/api/v1/code/run",
        headers=auth_headers,
        json={
            "language": "python",
            "source_code": PYTHON_HELLO,
            "course_code": "CS301",
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["exit_code"] == 0
    assert "hello playground" in data["stdout"]


@pytest.mark.asyncio
async def test_code_run_blocks_unsafe_python(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.post(
        "/api/v1/code/run",
        headers=auth_headers,
        json={
            "language": "python",
            "source_code": "import os\nprint(os.getcwd())",
            "course_code": "CS301",
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["exit_code"] != 0
    assert "Blocked" in data["stderr"]


@pytest.mark.asyncio
async def test_code_review(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.post(
        "/api/v1/code/review",
        headers=auth_headers,
        json={
            "language": "python",
            "source_code": "def add(a, b):\n    return a + b",
            "course_code": "CS301",
            "problem_description": "Implement addition",
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert 0 <= data["score"] <= 1
    assert data["summary"]
    assert isinstance(data["hints"], list)


@pytest.mark.asyncio
async def test_code_run_updates_twin(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    twin_before = await client.get(
        "/api/v1/twin/me?course_code=CS301",
        headers=auth_headers,
    )
    coding_before = twin_before.json()["data"]["dimensions"]["coding_ability"]

    await client.post(
        "/api/v1/code/run",
        headers=auth_headers,
        json={
            "language": "python",
            "source_code": PYTHON_HELLO,
            "course_code": "CS301",
        },
    )

    twin_after = await client.get(
        "/api/v1/twin/me?course_code=CS301",
        headers=auth_headers,
    )
    coding_after = twin_after.json()["data"]["dimensions"]["coding_ability"]
    assert coding_after >= coding_before


@pytest.mark.asyncio
async def test_code_submissions_list(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    await client.post(
        "/api/v1/code/run",
        headers=auth_headers,
        json={
            "language": "python",
            "source_code": PYTHON_HELLO,
            "course_code": "CS301",
        },
    )

    response = await client.get(
        "/api/v1/code/submissions/me",
        headers=auth_headers,
    )
    assert response.status_code == 200
    subs = response.json()["data"]
    assert len(subs) >= 1
    assert subs[0]["language"] == "python"
