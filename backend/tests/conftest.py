"""
Pytest configuration and fixtures.
"""
import pytest
import asyncio
from httpx import AsyncClient
from app.main import app


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
async def client():
    """Create test client."""
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


@pytest.fixture
def sample_lead():
    """Sample lead data for testing."""
    return {
        "company_name": "Test Company",
        "website_url": "https://testcompany.com",
        "contact_email": "contact@testcompany.com",
        "contact_phone": "+1234567890",
        "industry": "Technology",
        "location": "San Francisco, CA",
        "scrape_source": "test",
    }


@pytest.fixture
def sample_email_request():
    """Sample email request for testing."""
    return {
        "lead_id": "test-lead-id",
        "subject": "Test Subject",
        "body": "Test email body",
        "auto_approve": False,
    }
