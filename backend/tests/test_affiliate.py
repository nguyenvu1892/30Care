import pytest
from app.models.affiliate import AffiliateClick


def test_affiliate_click_model():
    assert AffiliateClick.__tablename__ == "affiliate_clicks"
    assert hasattr(AffiliateClick, "user_id")
    assert hasattr(AffiliateClick, "product_id")
    assert hasattr(AffiliateClick, "affiliate_network")
    assert hasattr(AffiliateClick, "click_url")
    assert hasattr(AffiliateClick, "clicked_at")
