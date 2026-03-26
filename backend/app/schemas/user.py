import uuid
from datetime import datetime
from pydantic import BaseModel


class UserRegisterRequest(BaseModel):
    firebase_token: str


class UserResponse(BaseModel):
    id: str
    email: str
    display_name: str | None
    avatar_url: str | None
    subscription_tier: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserProfileRequest(BaseModel):
    age_range: str | None = None
    skin_type: str | None = None
    concerns: list[str] | None = None
    undertone: str | None = None
    budget: str | None = None


class UserProfileResponse(BaseModel):
    age_range: str | None
    skin_type: str | None
    concerns: list[str] | None
    undertone: str | None
    budget: str | None

    model_config = {"from_attributes": True}
