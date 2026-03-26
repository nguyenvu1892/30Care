import pytest
from unittest.mock import patch
from httpx import AsyncClient, ASGITransport
from app.services.ai_progress import ProgressService
from app.models.skin_analysis import ProgressPhoto
from app.main import app
from app.database import Base, async_engine


def test_progress_photo_model_fields():
    assert ProgressPhoto.__tablename__ == "progress_photos"
    assert hasattr(ProgressPhoto, "user_id")
    assert hasattr(ProgressPhoto, "image_url")
    assert hasattr(ProgressPhoto, "category")
    assert hasattr(ProgressPhoto, "skin_score")
    assert hasattr(ProgressPhoto, "ai_comparison")


@pytest.mark.asyncio
async def test_compare_photos():
    service = ProgressService()
    mock_result = {
        "improvement_score": 15,
        "changes": ["Reduced acne", "Better hydration"],
        "tips": ["Continue current routine"],
    }
    with patch.object(service, "_call_gemini_compare", return_value=mock_result):
        result = await service.compare(b"old-image", b"new-image")
    assert result["improvement_score"] == 15
    assert len(result["changes"]) >= 1


@pytest.fixture(autouse=True)
async def setup_database():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_progress_timeline_requires_auth():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/ai/progress/timeline")
    assert response.status_code == 401
