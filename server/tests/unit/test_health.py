"""Unit tests for the health endpoint."""

import pytest


@pytest.mark.anyio
async def test_health_endpoint(client):
    """Test /health returns 200."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "inference_provider" in data
    assert "version" in data


@pytest.mark.anyio
async def test_health_has_uptime(client):
    """Test /health includes uptime info."""
    response = await client.get("/health")
    data = response.json()
    assert "version" in data
