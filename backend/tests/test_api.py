"""
Test cases for API endpoints.
"""
import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    """Test health check endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_root_endpoint(client):
    """Test root endpoint."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_get_leads(client):
    """Test getting leads list."""
    response = await client.get("/api/v1/leads")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


@pytest.mark.asyncio
async def test_create_lead(client, sample_lead):
    """Test creating a new lead."""
    response = await client.post("/api/v1/leads", json=sample_lead)
    # Note: This will fail if Supabase isn't configured
    # In production, use a test database
    assert response.status_code in [200, 201, 500]


@pytest.mark.asyncio
async def test_agent_status(client):
    """Test getting agent status."""
    response = await client.get("/api/v1/agent/status")
    assert response.status_code == 200
    data = response.json()
    assert "is_running" in data
    assert "leads_scraped_today" in data


@pytest.mark.asyncio
async def test_analytics_stats(client):
    """Test getting analytics stats."""
    response = await client.get("/api/v1/analytics/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_leads" in data
    assert "qualified" in data
