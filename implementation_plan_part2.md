# Aura Sprint 1 - Part 2: Tasks 7-12

> Continues from [implementation_plan.md](file:///C:/Users/Admin/.gemini/antigravity/brain/af51b9d9-aede-4e75-807a-b5d4a73086de/implementation_plan.md). Same conventions: TDD, bite-sized steps, exact code.

---

## Task 7: Product Model + CRUD API

**Files:**
- Create: `backend/app/models/product.py`
- Create: `backend/app/schemas/product.py`
- Create: `backend/app/api/products.py`
- Modify: `backend/app/models/__init__.py`
- Modify: `backend/app/main.py` (add router)
- Test: `backend/tests/test_products.py`

- [ ] **Step 1: Write failing test `backend/tests/test_products.py`**

```python
import pytest
from app.models.product import Product


def test_product_model_fields():
    assert hasattr(Product, "id")
    assert hasattr(Product, "name")
    assert hasattr(Product, "brand")
    assert hasattr(Product, "category")
    assert hasattr(Product, "description_short")
    assert hasattr(Product, "ingredients_key")
    assert hasattr(Product, "how_to_use")
    assert hasattr(Product, "warnings")
    assert hasattr(Product, "image_url")
    assert hasattr(Product, "price_range")
    assert hasattr(Product, "tags")
    assert hasattr(Product, "affiliate_links")
    assert hasattr(Product, "status")
    assert hasattr(Product, "source_url")
    assert Product.__tablename__ == "products"
```

- [ ] **Step 2: Run test — Expected FAIL**

Run: `pytest tests/test_products.py -v`

- [ ] **Step 3: Create `backend/app/models/product.py`**

```python
import uuid
from datetime import datetime
from sqlalchemy import String, Text, DateTime, func
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(300), nullable=False, index=True)
    brand: Mapped[str] = mapped_column(String(200), nullable=False, index=True)
    category: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    description_short: Mapped[str | None] = mapped_column(Text)
    ingredients_key: Mapped[list[str] | None] = mapped_column(ARRAY(String))
    how_to_use: Mapped[str | None] = mapped_column(Text)
    warnings: Mapped[str | None] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(Text)
    price_range: Mapped[str | None] = mapped_column(String(50))
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String))
    affiliate_links: Mapped[dict | None] = mapped_column(JSONB, default={})
    status: Mapped[str] = mapped_column(String(20), default="draft", server_default="draft")
    source_url: Mapped[str | None] = mapped_column(Text)
    created_by_ai: Mapped[bool] = mapped_column(default=False, server_default="f")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
```

- [ ] **Step 4: Update `backend/app/models/__init__.py`**

```python
from app.models.user import User, UserProfile
from app.models.product import Product

__all__ = ["User", "UserProfile", "Product"]
```

- [ ] **Step 5: Create `backend/app/schemas/product.py`**

```python
import uuid
from datetime import datetime
from pydantic import BaseModel


class ProductResponse(BaseModel):
    id: uuid.UUID
    name: str
    brand: str
    category: str
    description_short: str | None
    ingredients_key: list[str] | None
    how_to_use: str | None
    warnings: str | None
    image_url: str | None
    price_range: str | None
    tags: list[str] | None
    affiliate_links: dict | None
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class ProductListParams(BaseModel):
    category: str | None = None
    brand: str | None = None
    tags: list[str] | None = None
    status: str = "approved"
    page: int = 1
    page_size: int = 20
```

- [ ] **Step 6: Create `backend/app/api/products.py`**

```python
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.models.product import Product
from app.schemas.product import ProductResponse

router = APIRouter(prefix="/api/v1/products", tags=["products"])


@router.get("", response_model=list[ProductResponse])
async def list_products(
    category: str | None = None,
    brand: str | None = None,
    status: str = "approved",
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    query = select(Product).where(Product.status == status)
    if category:
        query = query.where(Product.category == category)
    if brand:
        query = query.where(Product.brand == brand)
    query = query.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(product_id: UUID, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product).where(Product.id == product_id))
    product = result.scalar_one_or_none()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
```

- [ ] **Step 7: Add router to `main.py`, generate migration, run tests**

Run: `pytest tests/test_products.py -v` → Expected: PASS
Run: `alembic revision --autogenerate -m "create products table"`
Run: `alembic upgrade head`

- [ ] **Step 8: Commit**

```bash
git add -A && git commit -m "feat: Product model + CRUD API"
```

---

## Task 8: Routine Model + API

**Files:**
- Create: `backend/app/models/routine.py`
- Create: `backend/app/schemas/routine.py`
- Create: `backend/app/api/routines.py`
- Test: `backend/tests/test_routines.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from app.models.routine import Routine, UserRoutine, RoutineLog


def test_routine_model_fields():
    assert Routine.__tablename__ == "routines"
    assert hasattr(Routine, "name")
    assert hasattr(Routine, "steps")
    assert hasattr(Routine, "time_of_day")
    assert hasattr(Routine, "skin_types")
    assert hasattr(Routine, "is_premium")


def test_user_routine_fields():
    assert UserRoutine.__tablename__ == "user_routines"
    assert hasattr(UserRoutine, "user_id")
    assert hasattr(UserRoutine, "routine_id")
    assert hasattr(UserRoutine, "is_active")
```

- [ ] **Step 2: Run test — Expected FAIL**

- [ ] **Step 3: Create `backend/app/models/routine.py`**

```python
import uuid
from datetime import datetime
from sqlalchemy import String, Boolean, Text, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID, ARRAY, JSONB
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base


class Routine(Base):
    __tablename__ = "routines"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    steps: Mapped[dict | None] = mapped_column(JSONB)
    time_of_day: Mapped[str] = mapped_column(String(20), default="morning")
    skin_types: Mapped[list[str] | None] = mapped_column(ARRAY(String))
    tags: Mapped[list[str] | None] = mapped_column(ARRAY(String))
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    image_url: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class UserRoutine(Base):
    __tablename__ = "user_routines"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    routine_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("routines.id"), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    progress: Mapped[dict | None] = mapped_column(JSONB, default={})
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class RoutineLog(Base):
    __tablename__ = "routine_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    routine_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("routines.id"), nullable=False)
    completed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    notes: Mapped[str | None] = mapped_column(Text)
```

- [ ] **Step 4: Create API + schema, add router, generate migration, run tests → PASS**

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: Routine model + subscribe/log API"
```

---

## Task 9: Affiliate Click Tracking

**Files:**
- Create: `backend/app/models/affiliate.py`
- Create: `backend/app/api/affiliate.py`
- Test: `backend/tests/test_affiliate.py`

- [ ] **Step 1: Write failing test**

```python
from app.models.affiliate import AffiliateClick


def test_affiliate_click_model():
    assert AffiliateClick.__tablename__ == "affiliate_clicks"
    assert hasattr(AffiliateClick, "user_id")
    assert hasattr(AffiliateClick, "product_id")
    assert hasattr(AffiliateClick, "affiliate_network")
    assert hasattr(AffiliateClick, "click_url")
```

- [ ] **Step 2: Implement model, API endpoint `POST /api/v1/products/{id}/click`, migration**

- [ ] **Step 3: Run tests → PASS, Commit**

```bash
git add -A && git commit -m "feat: Affiliate click tracking"
```

---

## Task 10: AWS S3 Media Upload Service

**Files:**
- Create: `backend/app/services/s3_service.py`
- Create: `backend/app/api/media.py`
- Test: `backend/tests/test_s3_service.py`

- [ ] **Step 1: Write failing test with mocked boto3**

```python
import pytest
from unittest.mock import patch, MagicMock
from app.services.s3_service import S3Service


@pytest.mark.asyncio
async def test_generate_presigned_url():
    with patch("app.services.s3_service.boto3.client") as mock_client:
        mock_client.return_value.generate_presigned_url.return_value = "https://s3.amazonaws.com/test"
        service = S3Service()
        url = service.generate_upload_url("images/test.jpg")
    assert url.startswith("https://")
```

- [ ] **Step 2: Implement `S3Service`**

```python
import boto3
from app.config import get_settings


class S3Service:
    def __init__(self):
        settings = get_settings()
        self.client = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_S3_REGION,
        )
        self.bucket = settings.AWS_S3_BUCKET

    def generate_upload_url(self, key: str, expires_in: int = 3600) -> str:
        return self.client.generate_presigned_url(
            "put_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_in,
        )

    def generate_download_url(self, key: str, expires_in: int = 3600) -> str:
        return self.client.generate_presigned_url(
            "get_object",
            Params={"Bucket": self.bucket, "Key": key},
            ExpiresIn=expires_in,
        )
```

- [ ] **Step 3: Run tests → PASS, Commit**

```bash
git add -A && git commit -m "feat: S3 presigned URL service"
```

---

## Task 11: Redis Caching Layer

**Files:**
- Create: `backend/app/services/cache.py`
- Test: `backend/tests/test_cache.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from unittest.mock import AsyncMock, patch
from app.services.cache import CacheService


@pytest.mark.asyncio
async def test_cache_set_and_get():
    mock_redis = AsyncMock()
    mock_redis.get.return_value = b'{"name": "test"}'
    with patch("app.services.cache.redis_client", mock_redis):
        service = CacheService()
        result = await service.get("test_key")
    assert result == {"name": "test"}
```

- [ ] **Step 2: Implement `CacheService`**

```python
import json
from redis.asyncio import from_url as redis_from_url
from app.config import get_settings

redis_client = redis_from_url(get_settings().REDIS_URL, decode_responses=False)


class CacheService:
    async def get(self, key: str) -> dict | None:
        data = await redis_client.get(key)
        return json.loads(data) if data else None

    async def set(self, key: str, value: dict, ttl: int = 300):
        await redis_client.set(key, json.dumps(value), ex=ttl)

    async def delete(self, key: str):
        await redis_client.delete(key)
```

- [ ] **Step 3: Run tests → PASS, Commit**

```bash
git add -A && git commit -m "feat: Redis caching service"
```

---

## Task 12: Onboarding Quiz API

**Files:**
- Create: `backend/app/api/users.py`
- Test: `backend/tests/test_quiz.py`

- [ ] **Step 1: Write failing test**

```python
import pytest
from unittest.mock import patch
from httpx import AsyncClient, ASGITransport
from app.main import app


@pytest.mark.asyncio
async def test_submit_quiz():
    # Test requires authenticated user - mock dependency
    quiz_data = {
        "age_range": "30-35",
        "skin_type": "dry",
        "concerns": ["aging", "wrinkles"],
        "undertone": "warm",
        "budget": "high-end",
    }
    # Verify endpoint exists and validates schema
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.post("/api/v1/users/quiz", json=quiz_data)
    assert response.status_code in [401, 201]  # 401 = no auth, expected
```

- [ ] **Step 2: Implement quiz endpoint**

```python
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User, UserProfile
from app.schemas.user import UserProfileRequest, UserProfileResponse

router = APIRouter(prefix="/api/v1/users", tags=["users"])


@router.post("/quiz", response_model=UserProfileResponse, status_code=201)
async def submit_quiz(
    quiz: UserProfileRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserProfile).where(UserProfile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if profile:
        for field, value in quiz.model_dump(exclude_unset=True).items():
            setattr(profile, field, value)
    else:
        profile = UserProfile(user_id=current_user.id, **quiz.model_dump())
        db.add(profile)

    await db.commit()
    await db.refresh(profile)
    return profile
```

- [ ] **Step 3: Add router to main.py, run tests → PASS**

- [ ] **Step 4: Final integration check**

Run: `docker-compose up -d && docker-compose exec api alembic upgrade head`
Run: `docker-compose exec api pytest tests/ -v --tb=short`
Expected: ALL tests PASS
Verify: `http://localhost:8000/docs` shows all endpoints

- [ ] **Step 5: Commit**

```bash
git add -A && git commit -m "feat: Onboarding Quiz API + Sprint 1 complete"
```
