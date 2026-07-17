import asyncio
import pytest
from httpx import AsyncClient, ASGITransport

from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_create_and_get_task():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        create_resp = await ac.post("/tasks", json={"name": "test-task", "payload": {"x": 1}})
        assert create_resp.status_code == 202
        task_id = create_resp.json()["task_id"]
        assert create_resp.json()["status"] == "queued"

        get_resp = await ac.get(f"/tasks/{task_id}")
        assert get_resp.status_code == 200
        assert get_resp.json()["task_id"] == task_id


@pytest.mark.asyncio
async def test_get_nonexistent_task_returns_404():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/tasks/does-not-exist")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_rate_limiter_blocks_excess_requests():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        responses = [await ac.get("/health") for _ in range(25)]
    statuses = [r.status_code for r in responses]
    assert 429 in statuses  # confirms the limiter actually engages
