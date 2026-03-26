# Aura Backend Foundation - Sprint 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the FastAPI backend with PostgreSQL, Firebase Auth, core API endpoints, S3 media, and Redis caching.

**Architecture:** Layered FastAPI app (Router → Service → Repository → DB). Firebase Auth for token verification. SQLAlchemy ORM + Alembic migrations. Pydantic v2 schemas.

**Tech Stack:** Python 3.12, FastAPI, SQLAlchemy 2.0, Alembic, PostgreSQL 16, Redis 7, Firebase Admin SDK, boto3, Docker Compose, pytest + httpx

---

## Task 1: Project Scaffolding

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/config.py`
- Create: `backend/.env.example`
- Test: `backend/tests/test_health.py`

- [ ] **Step 1: Create `backend/pyproject.toml`**

```toml
[project]
name = "aura-backend"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = [
    "fastapi[standard]>=0.115.0",
    "uvicorn[standard]>=0.30.0",
    "sqlalchemy[asyncio]>=2.0.30",
    "asyncpg>=0.29.0",
    "alembic>=1.13.0",
    "pydantic-settings>=2.3.0",
    "firebase-admin>=6.5.0",
    "boto3>=1.34.0",
    "redis>=5.0.0",
    "celery[redis]>=5.4.0",
    "httpx>=0.27.0",
    "beautifulsoup4>=4.12.0",
    "google-generativeai>=0.8.0",
    "python-multipart>=0.0.9",
    "passlib[bcrypt]>=1.7.4",
    "python-jose[cryptography]>=3.3.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=8.2.0",
    "pytest-asyncio>=0.23.0",
    "httpx>=0.27.0",
    "pytest-cov>=5.0.0",
    "ruff>=0.5.0",
]
```

- [ ] **Step 2: Create `backend/app/config.py`**

```python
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
```

- [ ] **Step 3: Create `backend/app/main.py`**

```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/health", tags=["system"])
    async def health_check():
        return {"status": "healthy", "version": settings.APP_VERSION}

    return app


app = create_app()
```

- [ ] **Step 4: Create `backend/.env.example`**

```env
DEBUG=true
DATABASE_URL=postgresql+asyncpg://aura:aura@localhost:5432/aura
REDIS_URL=redis://localhost:6379/0
FIREBASE_CREDENTIALS_PATH=firebase-credentials.json
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_S3_BUCKET=aura-media
AWS_S3_REGION=us-east-1
GEMINI_API_KEY=
```

- [ ] **Step 5: Create `backend/app/__init__.py`** (empty file)

- [ ] **Step 6: Create `backend/tests/__init__.py`** (empty file)

- [ ] **Step 7: Write failing test `backend/tests/test_health.py`**

```python
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_health_check():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
```

- [ ] **Step 8: Create `backend/pytest.ini`**

```ini
[pytest]
asyncio_mode = auto
testpaths = tests
```

- [ ] **Step 9: Install dependencies and run test**

Run: `cd backend && pip install -e ".[dev]"`
Run: `pytest tests/test_health.py -v`
Expected: PASS — `test_health_check PASSED`

- [ ] **Step 10: Verify server starts**

Run: `cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000`
Verify: Open `http://localhost:8000/docs` → Swagger UI loads with `/health` endpoint

- [ ] **Step 11: Commit**

```bash
git init && git add -A && git commit -m "feat: project scaffolding with FastAPI + health endpoint"
```

---

## Task 2: Database Configuration (SQLAlchemy + Alembic)

**Files:**
- Create: `backend/app/database.py`
- Create: `backend/alembic.ini`
- Create: `backend/alembic/env.py`
- Create: `backend/alembic/script.py.mako`
- Test: `backend/tests/test_database.py`

- [ ] **Step 1: Write failing test `backend/tests/test_database.py`**

```python
import pytest
from app.database import async_engine, AsyncSessionLocal


@pytest.mark.asyncio
async def test_engine_created():
    assert async_engine is not None
    assert "postgresql" in str(async_engine.url)


@pytest.mark.asyncio
async def test_session_factory():
    async with AsyncSessionLocal() as session:
        result = await session.execute("SELECT 1")
        assert result is not None
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_database.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app.database'`

- [ ] **Step 3: Create `backend/app/database.py`**

```python
from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from app.config import get_settings

settings = get_settings()

async_engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=20,
    max_overflow=10,
)

AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
```

- [ ] **Step 4: Init Alembic**

Run: `cd backend && alembic init alembic`
Then edit `alembic/env.py` to use async engine:

```python
import asyncio
from logging.config import fileConfig
from sqlalchemy.ext.asyncio import async_engine_from_config
from sqlalchemy import pool
from alembic import context
from app.database import Base
from app.config import get_settings

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

config.set_main_option("sqlalchemy.url", get_settings().DATABASE_URL)
target_metadata = Base.metadata


def run_migrations_offline():
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations():
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online():
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
```

- [ ] **Step 5: Run test (requires running PostgreSQL)**

Run: `pytest tests/test_database.py -v`
Expected: PASS

- [ ] **Step 6: Commit**

```bash
git add -A && git commit -m "feat: async SQLAlchemy + Alembic setup"
```

---

## Task 3: User Model + Migration

**Files:**
- Create: `backend/app/models/__init__.py`
- Create: `backend/app/models/user.py`
- Test: `backend/tests/test_models.py`

- [ ] **Step 1: Write failing test `backend/tests/test_models.py`**

```python
import pytest
from app.models.user import User


def test_user_model_has_required_fields():
    assert hasattr(User, "id")
    assert hasattr(User, "firebase_uid")
    assert hasattr(User, "email")
    assert hasattr(User, "display_name")
    assert hasattr(User, "avatar_url")
    assert hasattr(User, "subscription_tier")
    assert hasattr(User, "is_active")
    assert hasattr(User, "created_at")


def test_user_tablename():
    assert User.__tablename__ == "users"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_models.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'app.models'`

- [ ] **Step 3: Create `backend/app/models/__init__.py`**

```python
from app.models.user import User

__all__ = ["User"]
```

- [ ] **Step 4: Create `backend/app/models/user.py`**

```python
import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, DateTime, Text, func
from sqlalchemy.dialects.postgresql import UUID, ARRAY
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    firebase_uid: Mapped[str] = mapped_column(
        String(128), unique=True, nullable=False, index=True
    )
    email: Mapped[str] = mapped_column(
        String(255), unique=True, nullable=False, index=True
    )
    display_name: Mapped[str | None] = mapped_column(String(100))
    avatar_url: Mapped[str | None] = mapped_column(Text)
    subscription_tier: Mapped[str] = mapped_column(
        String(20), default="free", server_default="free"
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, server_default="t")
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), nullable=False, unique=True, index=True
    )
    age_range: Mapped[str | None] = mapped_column(String(20))
    skin_type: Mapped[str | None] = mapped_column(String(30))
    concerns: Mapped[list[str] | None] = mapped_column(ARRAY(String))
    undertone: Mapped[str | None] = mapped_column(String(20))
    budget: Mapped[str | None] = mapped_column(String(20))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
```

- [ ] **Step 5: Run test to verify it passes**

Run: `pytest tests/test_models.py -v`
Expected: PASS

- [ ] **Step 6: Generate Alembic migration**

Run: `cd backend && alembic revision --autogenerate -m "create users and user_profiles"`
Run: `alembic upgrade head`
Expected: Tables `users` and `user_profiles` created in PostgreSQL

- [ ] **Step 7: Commit**

```bash
git add -A && git commit -m "feat: User + UserProfile models with migration"
```

---

## Task 4: Firebase Auth Verification Service

**Files:**
- Create: `backend/app/services/__init__.py`
- Create: `backend/app/services/firebase_auth.py`
- Create: `backend/app/dependencies.py`
- Test: `backend/tests/test_firebase_auth.py`

- [ ] **Step 1: Write failing test `backend/tests/test_firebase_auth.py`**

```python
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_firebase_auth.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Create `backend/app/services/__init__.py`** (empty file)

- [ ] **Step 4: Create `backend/app/services/firebase_auth.py`**

```python
import firebase_admin
from firebase_admin import auth, credentials
from app.config import get_settings

settings = get_settings()

if not firebase_admin._apps:
    try:
        cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
        firebase_admin.initialize_app(cred)
    except (FileNotFoundError, ValueError):
        firebase_admin.initialize_app()


async def verify_firebase_token(id_token: str) -> dict | None:
    try:
        decoded_token = auth.verify_id_token(id_token)
        return decoded_token
    except Exception:
        return None
```

- [ ] **Step 5: Create `backend/app/dependencies.py`**

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.services.firebase_auth import verify_firebase_token
from app.models.user import User

security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: AsyncSession = Depends(get_db),
) -> User:
    token_data = await verify_firebase_token(credentials.credentials)
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
        )
    result = await db.execute(
        select(User).where(User.firebase_uid == token_data["uid"])
    )
    user = result.scalar_one_or_none()
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found. Please register first.",
        )
    return user
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `pytest tests/test_firebase_auth.py -v`
Expected: PASS — both tests green

- [ ] **Step 7: Commit**

```bash
git add -A && git commit -m "feat: Firebase Auth verification + dependencies"
```

---

## Task 5: Auth API Endpoints

**Files:**
- Create: `backend/app/api/__init__.py`
- Create: `backend/app/api/auth.py`
- Create: `backend/app/schemas/__init__.py`
- Create: `backend/app/schemas/user.py`
- Modify: `backend/app/main.py` (add router)
- Test: `backend/tests/test_auth_api.py`

- [ ] **Step 1: Create `backend/app/schemas/user.py`**

```python
import uuid
from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserRegisterRequest(BaseModel):
    firebase_token: str


class UserResponse(BaseModel):
    id: uuid.UUID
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
```

- [ ] **Step 2: Write failing test `backend/tests/test_auth_api.py`**

```python
import pytest
from unittest.mock import patch
from httpx import AsyncClient, ASGITransport
from app.main import app


MOCK_FIREBASE_TOKEN = {
    "uid": "test-uid-001",
    "email": "user@aura.com",
    "name": "Aura User",
    "picture": None,
}


@pytest.mark.asyncio
async def test_register_new_user():
    with patch(
        "app.services.firebase_auth.verify_firebase_token",
        return_value=MOCK_FIREBASE_TOKEN,
    ):
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as client:
            response = await client.post(
                "/api/v1/auth/register",
                json={"firebase_token": "mock-token"},
            )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "user@aura.com"


@pytest.mark.asyncio
async def test_register_requires_token():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/auth/register", json={})
    assert response.status_code == 422
```

- [ ] **Step 3: Run test to verify it fails**

Run: `pytest tests/test_auth_api.py -v`
Expected: FAIL — route not found (404)

- [ ] **Step 4: Create `backend/app/api/__init__.py`** and `backend/app/schemas/__init__.py`** (empty files)

- [ ] **Step 5: Create `backend/app/api/auth.py`**

```python
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.services.firebase_auth import verify_firebase_token
from app.schemas.user import UserRegisterRequest, UserResponse
from app.models.user import User

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])


@router.post("/register", response_model=UserResponse, status_code=201)
async def register(
    request: UserRegisterRequest,
    db: AsyncSession = Depends(get_db),
):
    token_data = await verify_firebase_token(request.firebase_token)
    if token_data is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Firebase token",
        )

    existing = await db.execute(
        select(User).where(User.firebase_uid == token_data["uid"])
    )
    if existing.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="User already registered",
        )

    user = User(
        firebase_uid=token_data["uid"],
        email=token_data.get("email", ""),
        display_name=token_data.get("name"),
        avatar_url=token_data.get("picture"),
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user


@router.get("/me", response_model=UserResponse)
async def get_me(
    current_user: User = Depends(
        __import__("app.dependencies", fromlist=["get_current_user"]).get_current_user
    ),
):
    return current_user
```

- [ ] **Step 6: Add router to `backend/app/main.py`**

Add after CORS middleware:

```python
from app.api.auth import router as auth_router

# inside create_app(), after middleware:
app.include_router(auth_router)
```

- [ ] **Step 7: Run tests**

Run: `pytest tests/test_auth_api.py -v`
Expected: PASS (requires DB running)

- [ ] **Step 8: Commit**

```bash
git add -A && git commit -m "feat: Auth API - register + /me endpoints"
```

---

## Task 6: Docker Compose for Local Dev

**Files:**
- Create: `backend/Dockerfile`
- Create: `backend/docker-compose.yml`

- [ ] **Step 1: Create `backend/Dockerfile`**

```dockerfile
FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml .
RUN pip install --no-cache-dir -e ".[dev]"

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--reload"]
```

- [ ] **Step 2: Create `backend/docker-compose.yml`**

```yaml
services:
  db:
    image: postgres:16-alpine
    environment:
      POSTGRES_DB: aura
      POSTGRES_USER: aura
      POSTGRES_PASSWORD: aura
    ports:
      - "5432:5432"
    volumes:
      - pgdata:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://aura:aura@db:5432/aura
      REDIS_URL: redis://redis:6379/0
      DEBUG: "true"
    depends_on:
      - db
      - redis
    volumes:
      - .:/app

volumes:
  pgdata:
```

- [ ] **Step 3: Verify Docker Compose starts**

Run: `cd backend && docker-compose up -d`
Run: `docker-compose ps`
Expected: 3 containers running (db, redis, api)
Verify: `curl http://localhost:8000/health` returns `{"status":"healthy",...}`

- [ ] **Step 4: Run migrations inside container**

Run: `docker-compose exec api alembic upgrade head`
Expected: Tables created successfully

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: Docker Compose - FastAPI + PostgreSQL + Redis"
```
