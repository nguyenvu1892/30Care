from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    APP_NAME: str = "Aura API"
    APP_VERSION: str = "0.1.0"
    DEBUG: bool = False

    DATABASE_URL: str = "postgresql+asyncpg://aura:aura@localhost:5432/aura"
    REDIS_URL: str = "redis://localhost:6379/0"

    FIREBASE_CREDENTIALS_PATH: str = "firebase-credentials.json"

    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_S3_BUCKET: str = "aura-media"
    AWS_S3_REGION: str = "us-east-1"

    GEMINI_API_KEY: str = ""

    CORS_ORIGINS: list[str] = ["*"]

    model_config = {"env_file": ".env", "extra": "ignore"}


@lru_cache
def get_settings() -> Settings:
    return Settings()
