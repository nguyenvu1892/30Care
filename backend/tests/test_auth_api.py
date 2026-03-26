import pytest
from unittest.mock import patch, AsyncMock
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database import Base, async_engine


MOCK_FIREBASE_TOKEN = {
    "uid": "test-uid-001",
    "email": "user@aura.com",
    "name": "Aura User",
    "picture": None,
}


@pytest.fixture(autouse=True)
async def setup_database():
    """Create tables before each test, drop after."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_register_new_user():
    with patch(
        "app.api.auth.verify_firebase_token",
        return_value=MOCK_FIREBASE_TOKEN,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/register",
                json={"firebase_token": "mock-token"},
            )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "user@aura.com"
    assert data["display_name"] == "Aura User"
    assert data["subscription_tier"] == "free"
    assert data["is_active"] is True


@pytest.mark.asyncio
async def test_register_duplicate_user():
    with patch(
        "app.api.auth.verify_firebase_token",
        return_value=MOCK_FIREBASE_TOKEN,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            # First registration
            await client.post(
                "/api/v1/auth/register",
                json={"firebase_token": "mock-token"},
            )
            # Second registration should fail
            response = await client.post(
                "/api/v1/auth/register",
                json={"firebase_token": "mock-token"},
            )
    assert response.status_code == 409


@pytest.mark.asyncio
async def test_register_requires_token():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/auth/register", json={})
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_invalid_token():
    with patch(
        "app.api.auth.verify_firebase_token",
        return_value=None,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/register",
                json={"firebase_token": "bad-token"},
            )
    assert response.status_code == 401
