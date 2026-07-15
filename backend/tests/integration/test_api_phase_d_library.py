"""Phase D AI Library integration tests."""

import pytest


SAMPLE_TEXT = b"""
Graph Traversal includes BFS and DFS. BFS uses a queue. DFS uses recursion.
Binary Search Trees maintain sorted order with O(log n) average search.
Recursion requires a base case to terminate.
""".strip()


@pytest.mark.asyncio
async def test_library_upload_and_list(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    upload = await client.post(
        "/api/v1/library/upload?course_code=CS301",
        headers=auth_headers,
        files={"file": ("notes.txt", SAMPLE_TEXT, "text/plain")},
    )
    assert upload.status_code == 200
    doc = upload.json()["data"]
    assert doc["status"] == "ready"
    assert doc["chunk_count"] >= 1

    listing = await client.get(
        "/api/v1/library/documents?course_code=CS301",
        headers=auth_headers,
    )
    assert listing.status_code == 200
    docs = listing.json()["data"]
    assert any(d["id"] == doc["id"] for d in docs)


@pytest.mark.asyncio
async def test_library_search(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)
    await client.post(
        "/api/v1/library/upload?course_code=CS301",
        headers=auth_headers,
        files={"file": ("graphs.txt", SAMPLE_TEXT, "text/plain")},
    )

    search = await client.get(
        "/api/v1/library/search?course_code=CS301&q=graph+traversal",
        headers=auth_headers,
    )
    assert search.status_code == 200
    hits = search.json()["data"]["hits"]
    assert len(hits) >= 1
    assert "graph" in hits[0]["chunk_text"].lower()


@pytest.mark.asyncio
async def test_library_summarize_and_flashcards(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)
    upload = await client.post(
        "/api/v1/library/upload?course_code=CS301",
        headers=auth_headers,
        files={"file": ("study.txt", SAMPLE_TEXT, "text/plain")},
    )
    doc_id = upload.json()["data"]["id"]

    summary = await client.post(
        f"/api/v1/library/{doc_id}/summarize",
        headers=auth_headers,
    )
    assert summary.status_code == 200
    assert len(summary.json()["data"]["summary"]) > 20

    cards = await client.post(
        f"/api/v1/library/{doc_id}/flashcards",
        headers=auth_headers,
    )
    assert cards.status_code == 200
    assert len(cards.json()["data"]["flashcards"]) >= 2


@pytest.mark.asyncio
async def test_knowledge_graph(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)

    response = await client.get(
        "/api/v1/library/knowledge-graph?course_code=CS301",
        headers=auth_headers,
    )
    assert response.status_code == 200
    data = response.json()["data"]
    assert len(data["nodes"]) >= 5
    assert isinstance(data["edges"], list)


@pytest.mark.asyncio
async def test_ai_chat_uses_library_rag(client, auth_headers):
    await client.get("/api/v1/users/me", headers=auth_headers)
    await client.post(
        "/api/v1/library/upload?course_code=CS301",
        headers=auth_headers,
        files={"file": ("bst.txt", b"Binary search trees have O(log n) search.", "text/plain")},
    )

    chat = await client.post(
        "/api/v1/ai/chat",
        headers=auth_headers,
        json={
            "message": "Explain binary search trees from my library",
            "context": {
                "course_code": "CS301",
                "scene_id": "library",
                "lesson_id": "week_3",
            },
        },
    )
    assert chat.status_code == 200
    assert len(chat.json()["data"]["reply"]) > 10
