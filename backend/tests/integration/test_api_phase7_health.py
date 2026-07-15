"""Readiness probe integration test."""

import pytest


@pytest.mark.asyncio
async def test_ready_endpoint(client):
    response = await client.get("/ready")
    assert response.status_code == 200
    assert response.json()["data"]["status"] == "ready"
