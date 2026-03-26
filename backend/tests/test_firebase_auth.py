import pytest
from unittest.mock import patch, MagicMock
from app.services.firebase_auth import verify_firebase_token


@pytest.mark.asyncio
async def test_verify_valid_token():
    mock_decoded = {
        "uid": "firebase-uid-123",
        "email": "test@example.com",
        "name": "Test User",
        "picture": "https://example.com/photo.jpg",
    }
    with patch("app.services.firebase_auth.auth.verify_id_token", return_value=mock_decoded):
        result = await verify_firebase_token("valid-token-here")
    assert result["uid"] == "firebase-uid-123"
    assert result["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_verify_invalid_token():
    with patch(
        "app.services.firebase_auth.auth.verify_id_token",
        side_effect=Exception("Invalid token"),
    ):
        result = await verify_firebase_token("invalid-token")
    assert result is None
