import pytest
from httpx import AsyncClient
from src.main import app

@pytest.mark.asyncio
async def test_publish_and_stats():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        event = {
            "topic": "sensor.temp",
            "event_id": "evt-001",
            "timestamp": "2025-10-24T00:00:00Z",
            "source": "sensor-A",
            "payload": {"value": 25.5}
        }
        r = await ac.post("/publish", json=event)
        assert r.status_code == 200
        stats = await ac.get("/stats")
        assert stats.status_code == 200
        data = stats.json()
        assert data["received"] >= 1
