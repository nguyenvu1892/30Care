import pytest
from app.models.user import User, UserProfile


def test_user_model_has_required_fields():
    """Verify User model has all required fields."""
    assert hasattr(User, "id")
    assert hasattr(User, "firebase_uid")
    assert hasattr(User, "email")
    assert hasattr(User, "display_name")
    assert hasattr(User, "avatar_url")
    assert hasattr(User, "subscription_tier")
    assert hasattr(User, "is_active")
    assert hasattr(User, "created_at")
    assert hasattr(User, "updated_at")


def test_user_tablename():
    assert User.__tablename__ == "users"


def test_user_profile_has_required_fields():
    """Verify UserProfile model has all required fields."""
    assert hasattr(UserProfile, "id")
    assert hasattr(UserProfile, "user_id")
    assert hasattr(UserProfile, "age_range")
    assert hasattr(UserProfile, "skin_type")
    assert hasattr(UserProfile, "concerns")
    assert hasattr(UserProfile, "undertone")
    assert hasattr(UserProfile, "budget")


def test_user_profile_tablename():
    assert UserProfile.__tablename__ == "user_profiles"
