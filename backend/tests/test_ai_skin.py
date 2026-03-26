import pytest
from unittest.mock import patch, MagicMock, AsyncMock
from httpx import AsyncClient, ASGITransport
from app.models.skin_analysis import SkinAnalysis
from app.services.ai_skin import SkinAnalysisService
from app.main import app
from app.database import Base, async_engine


# === RED: Model tests ===

def test_skin_analysis_model_fields():
    assert SkinAnalysis.__tablename__ == "skin_analyses"
    assert hasattr(SkinAnalysis, "id")
    assert hasattr(SkinAnalysis, "user_id")
    assert hasattr(SkinAnalysis, "image_url")
    assert hasattr(SkinAnalysis, "skin_type")
    assert hasattr(SkinAnalysis, "skin_score")
    assert hasattr(SkinAnalysis, "concerns")
    assert hasattr(SkinAnalysis, "recommendations")
    assert hasattr(SkinAnalysis, "raw_analysis")
    assert hasattr(SkinAnalysis, "created_at")


# === RED: Service tests ===

MOCK_GEMINI_RESPONSE = {
    "skin_type": "combination",
    "skin_score": 72,
    "concerns": {
        "acne": 0.3,
        "wrinkles": 0.1,
        "dark_spots": 0.4,
        "pores": 0.5,
        "redness": 0.2,
        "dryness": 0.3,
        "oiliness": 0.6,
        "dark_circles": 0.2,
    },
    "age_estimate": "25-30",
    "recommendations": [
        "Use a gentle foaming cleanser",
        "Apply niacinamide serum for pore control",
        "Use SPF 50 daily",
    ],
}


@pytest.mark.asyncio
async def test_analyze_skin_returns_result():
    service = SkinAnalysisService()
    with patch.object(
        service, "_call_gemini", return_value=MOCK_GEMINI_RESPONSE
    ):
        result = await service.analyze(b"fake-image-bytes")
    assert result["skin_type"] == "combination"
    assert result["skin_score"] == 72
    assert "acne" in result["concerns"]
    assert len(result["recommendations"]) >= 1


# === RED: API tests ===

@pytest.fixture(autouse=True)
async def setup_database():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_skin_analysis_requires_auth():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/ai/skin-analysis")
    assert response.status_code == 401
