import pytest
from unittest.mock import patch, MagicMock
from app.services.s3_service import S3Service


def test_generate_upload_url():
    with patch("app.services.s3_service.boto3.client") as mock_client:
        mock_client.return_value.generate_presigned_url.return_value = (
            "https://s3.amazonaws.com/aura-media/images/test.jpg?signed"
        )
        service = S3Service()
        url = service.generate_upload_url("images/test.jpg")
    assert url.startswith("https://")
    assert "test.jpg" in url


def test_generate_download_url():
    with patch("app.services.s3_service.boto3.client") as mock_client:
        mock_client.return_value.generate_presigned_url.return_value = (
            "https://s3.amazonaws.com/aura-media/images/photo.jpg?signed"
        )
        service = S3Service()
        url = service.generate_download_url("images/photo.jpg")
    assert url.startswith("https://")
