import pytest

from backend.app.main import health_check


@pytest.mark.asyncio
async def test_health_endpoint_returns_ok():
    response = await health_check()
    assert response == {"status": "ok"}
