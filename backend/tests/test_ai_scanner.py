import pytest
from unittest.mock import patch
from app.services.ai_scanner import IngredientScannerService


MOCK_SCAN_RESULT = {
    "product_name": "CeraVe Moisturizing Cream",
    "ingredients": ["Aqua", "Glycerin", "Cetearyl Alcohol", "Ceramide NP"],
    "analysis": {
        "good_for_you": [
            {"name": "Ceramide NP", "benefit": "Restores skin barrier"},
            {"name": "Glycerin", "benefit": "Deep hydration"},
        ],
        "caution": [
            {"name": "Cetearyl Alcohol", "risk": "Mild irritant for very sensitive skin"},
        ],
        "harmful": [],
    },
    "overall_rating": "A",
    "verdict": "Excellent match for your dry skin type",
}


@pytest.mark.asyncio
async def test_scan_ingredients():
    service = IngredientScannerService()
    with patch.object(service, "_call_gemini_scan", return_value=MOCK_SCAN_RESULT):
        result = await service.scan(
            b"fake-label-image",
            skin_type="dry",
            concerns=["dryness", "redness"],
        )
    assert result["product_name"] == "CeraVe Moisturizing Cream"
    assert result["overall_rating"] == "A"
    assert len(result["ingredients"]) >= 1
    assert "good_for_you" in result["analysis"]


@pytest.mark.asyncio
async def test_scan_without_user_profile():
    service = IngredientScannerService()
    with patch.object(service, "_call_gemini_scan", return_value=MOCK_SCAN_RESULT):
        result = await service.scan(b"fake-image")
    assert result["overall_rating"] == "A"
