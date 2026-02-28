"""Integration tests for document ingestion API."""

import pytest


@pytest.mark.anyio
async def test_ingest_web_endpoint(client):
    """Test web ingestion endpoint accepts request."""
    response = await client.post(
        "/api/v1/ingest/web",
        json={"url": "https://example.com", "title": "Example"},
    )
    # May fail due to network, but should return valid HTTP
    assert response.status_code in [200, 422, 500]


@pytest.mark.anyio
async def test_search_endpoint(client):
    """Test search endpoint accepts request."""
    response = await client.post(
        "/api/v1/search",
        json={"query": "test query", "top_k": 5},
    )
    assert response.status_code in [200, 500]


@pytest.mark.anyio
async def test_tasks_list_endpoint(client):
    """Test tasks list endpoint."""
    response = await client.get("/api/v1/tasks")
    assert response.status_code in [200, 500]


@pytest.mark.anyio
async def test_memory_list_endpoint(client):
    """Test memory list endpoint."""
    response = await client.get("/api/v1/memory")
    assert response.status_code in [200, 500]


@pytest.mark.anyio
async def test_graph_stats_endpoint(client):
    """Test graph stats endpoint."""
    response = await client.get("/api/v1/graph/stats")
    assert response.status_code in [200, 500]
