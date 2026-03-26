import pytest
import numpy as np
from unittest.mock import patch, MagicMock
from app.services.ai_tryon import TryOnService


@pytest.fixture
def dummy_image_bytes():
    """Create a simple 100x100 black image as bytes."""
    img = np.zeros((100, 100, 3), dtype=np.uint8)
    import cv2
    _, buf = cv2.imencode(".jpg", img)
    return buf.tobytes()


def test_tryon_service_has_apply_method():
    service = TryOnService()
    assert hasattr(service, "apply_makeup")


@pytest.mark.asyncio
async def test_apply_lipstick(dummy_image_bytes):
    service = TryOnService()
    # Mock face mesh detection
    with patch.object(service, "_detect_landmarks") as mock_detect:
        # Simulate 468 landmarks (x, y, z) — just need lips area
        fake_landmarks = [(0.5, 0.5, 0.0)] * 468
        mock_detect.return_value = fake_landmarks
        result = await service.apply_makeup(
            dummy_image_bytes,
            makeup_type="lipstick",
            color=(200, 50, 50),
            intensity=0.6,
        )
    assert isinstance(result, bytes)
    assert len(result) > 0
