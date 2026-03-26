import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app
from app.database import Base, async_engine


@pytest.fixture(autouse=True)
async def setup_database():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_quiz_requires_auth():
    """Quiz endpoint should require authentication."""
    quiz_data = {
        "age_range": "30-35",
        "skin_type": "dry",
        "concerns": ["aging", "wrinkles"],
        "undertone": "warm",
        "budget": "high-end",
    }
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/users/quiz", json=quiz_data)
    assert response.status_code == 401  # No Bearer token → Unauthorized
