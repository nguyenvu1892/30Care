# Aura Backend — Complete Sprint 1 Implementation Plan

> **Tech Stack:** Python 3.11 · FastAPI · SQLAlchemy 2.0 (async) · **SQLite + aiosqlite** · Alembic · Firebase Auth · Pydantic v2 · boto3 · pytest
> **Runtime:** Local venv — **No Docker / No PostgreSQL / No Redis** (hardware constraint)

---

## Project Architecture

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              ← FastAPI app factory + routers
│   ├── config.py             ← Pydantic Settings (.env)
│   ├── database.py           ← Async SQLAlchemy engine + session
│   ├── dependencies.py       ← get_current_user (Bearer → Firebase → DB)
│   ├── api/
│   │   ├── __init__.py
│   │   ├── auth.py           ← /api/v1/auth/*
│   │   ├── products.py       ← /api/v1/products/*
│   │   ├── routines.py       ← /api/v1/routines/*
│   │   ├── users.py          ← /api/v1/users/*
│   │   ├── media.py          ← /api/v1/media/*
│   │   └── affiliate.py      ← /api/v1/products/{id}/click
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py           ← User, UserProfile
│   │   ├── product.py        ← Product
│   │   ├── routine.py        ← Routine, UserRoutine, RoutineLog
│   │   └── affiliate.py      ← AffiliateClick
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── product.py
│   │   └── routine.py
│   └── services/
│       ├── __init__.py
│       ├── firebase_auth.py  ← Token verification
│       ├── s3_service.py     ← Presigned URL generation
│       └── cache.py          ← In-memory cache (SQLite fallback)
├── alembic/
│   ├── env.py                ← render_as_batch=True for SQLite
│   └── versions/
├── tests/
│   ├── test_health.py
│   ├── test_database.py
│   ├── test_models.py
│   ├── test_firebase_auth.py
│   ├── test_auth_api.py
│   ├── test_products.py
│   ├── test_routines.py
│   ├── test_affiliate.py
│   ├── test_s3_service.py
│   ├── test_cache.py
│   └── test_quiz.py
├── pyproject.toml
├── pytest.ini
├── alembic.ini
├── .env
├── .env.example
└── aura.db                   ← SQLite database file
```

---

## API Endpoints Summary

| Method | Endpoint | Auth | Task |
|--------|----------|------|------|
| `GET` | `/health` | — | 1 |
| `POST` | `/api/v1/auth/register` | Firebase token (body) | 5 |
| `GET` | `/api/v1/auth/me` | Bearer | 5 |
| `GET` | `/api/v1/products` | — | 7 |
| `GET` | `/api/v1/products/{id}` | — | 7 |
| `POST` | `/api/v1/products/{id}/click` | Bearer | 9 |
| `GET` | `/api/v1/routines` | — | 8 |
| `POST` | `/api/v1/routines/{id}/subscribe` | Bearer | 8 |
| `POST` | `/api/v1/routines/{id}/log` | Bearer | 8 |
| `POST` | `/api/v1/users/quiz` | Bearer | 12 |
| `POST` | `/api/v1/media/upload-url` | Bearer | 10 |

---

## Task Status

| Task | Description | Status |
|------|-------------|--------|
| 1 | Project Scaffolding | ✅ Done |
| 2 | Database Configuration (SQLite) | ✅ Done |
| 3 | User Model + Migration | ✅ Done |
| 4 | Firebase Auth Service | ✅ Done |
| 5 | Auth API Endpoints | ✅ Done |
| 6 | ~~Docker Compose~~ | ⛔ Skipped |
| 7 | Product Model + CRUD API | ✅ Done |
| 8 | Routine Model + API | ✅ Done |
| 9 | Affiliate Click Tracking | ✅ Done |
| 10 | S3 Media Upload Service | ✅ Done |
| 11 | ~~Redis Caching~~ → In-Memory Cache | ✅ Done |
| 12 | Onboarding Quiz API | ✅ Done |

> **29/29 tests passing** across Tasks 1-12

---

## Completed Tasks Detail

### Task 1: Project Scaffolding ✅
- `pyproject.toml` — `aiosqlite`, Python ≥3.11
- `config.py` — `DATABASE_URL=sqlite+aiosqlite:///./aura.db`
- `main.py` — FastAPI factory + CORS + auth router + `/health`
- Tests: `test_health.py` (1 test)

### Task 2: Database Configuration ✅
- `database.py` — `create_async_engine` with `check_same_thread=False`
- `alembic/env.py` — `render_as_batch=True`
- Tests: `test_database.py` (4 tests)

### Task 3: User Model + Migration ✅
- `models/user.py` — `User` (String(36) PK), `UserProfile` (JSON for concerns)
- Migration applied → `users` + `user_profiles` tables in `aura.db`
- Tests: `test_models.py` (4 tests)

### Task 4: Firebase Auth Service ✅
- `services/firebase_auth.py` — `verify_firebase_token()`
- `dependencies.py` — `get_current_user()` dependency
- Tests: `test_firebase_auth.py` (2 tests)

### Task 5: Auth API Endpoints ✅
- `api/auth.py` — `POST /register`, `GET /me`
- `schemas/user.py` — Pydantic schemas
- Tests: `test_auth_api.py` (4 tests)

---

## Remaining Tasks — SQLite-Adapted

> **Important:** All remaining tasks use **SQLite-compatible types**: `String(36)` for UUIDs, `JSON` instead of `ARRAY`/`JSONB`, `server_default="0"` instead of `"f"`.

### Task 7: Product Model + CRUD API

**Files:** `models/product.py`, `schemas/product.py`, `api/products.py`, `tests/test_products.py`

**Model:** `Product` — name, brand, category, description_short, ingredients_key (JSON), tags (JSON), affiliate_links (JSON), status, source_url, created_by_ai

**API:** `GET /api/v1/products` (filter by category/brand/status, paginated), `GET /api/v1/products/{id}`

---

### Task 8: Routine Model + API

**Files:** `models/routine.py`, `schemas/routine.py`, `api/routines.py`, `tests/test_routines.py`

**Models:** `Routine`, `UserRoutine` (FK→users, FK→routines), `RoutineLog`

**API:** `GET /api/v1/routines`, `POST /api/v1/routines/{id}/subscribe`, `POST /api/v1/routines/{id}/log`

---

### Task 9: Affiliate Click Tracking

**Files:** `models/affiliate.py`, `api/affiliate.py`, `tests/test_affiliate.py`

**Model:** `AffiliateClick` (user_id FK, product_id FK, affiliate_network, click_url, clicked_at)

**API:** `POST /api/v1/products/{id}/click`

---

### Task 10: S3 Media Upload Service

**Files:** `services/s3_service.py`, `api/media.py`, `tests/test_s3_service.py`

**Service:** `S3Service.generate_upload_url()`, `generate_download_url()` — using mocked boto3 in tests

**API:** `POST /api/v1/media/upload-url`

---

### Task 11: In-Memory Cache (replaces Redis)

**Files:** `services/cache.py`, `tests/test_cache.py`

> Since Redis is unavailable without Docker, uses **in-memory dict cache with TTL**. Drop-in replaceable with Redis later.

---

### Task 12: Onboarding Quiz API

**Files:** `api/users.py`, `tests/test_quiz.py`

**API:** `POST /api/v1/users/quiz` (authenticated) — creates/updates `UserProfile`

---

## How to Run

```bash
# Install
cd c:\Users\Admin\Desktop\App US\backend
pip install -e ".[dev]"

# Test
pytest tests/ -v

# Migrate
alembic revision --autogenerate -m "description"
alembic upgrade head

# Run
uvicorn app.main:app --host 0.0.0.0 --port 8000
# → http://localhost:8000/docs (Swagger UI)
# → http://localhost:8000/health
```

---

# Sprint 2: AI Camera — Full Feature Suite

> **New Dependencies:** `google-generativeai` (Gemini Vision) · `mediapipe` · `Pillow` · `opencv-python-headless`
> **AI Backend:** Google Gemini 2.0 Flash (Vision API) — miễn phí, không cần GPU local

## AI Camera Architecture

```
Mobile App (Camera)
    │
    ▼
┌──────────────────────────────────────────────────┐
│  FastAPI Backend                                  │
│                                                   │
│  /api/v1/ai/skin-analysis    → Gemini Vision API │
│  /api/v1/ai/try-on           → MediaPipe + PIL   │
│  /api/v1/ai/scan-ingredient  → Gemini Vision API │
│  /api/v1/ai/progress         → DB Timeline       │
│                                                   │
│  services/                                        │
│  ├── ai_skin.py       ← Skin Analysis engine     │
│  ├── ai_tryon.py      ← Virtual Try-On engine    │
│  ├── ai_scanner.py    ← Ingredient Scanner       │
│  └── ai_progress.py   ← Before/After Tracking    │
└──────────────────────────────────────────────────┘
```

## New Files Structure

```
backend/app/
├── api/
│   └── ai.py                  ← All AI Camera endpoints
├── models/
│   └── skin_analysis.py       ← SkinAnalysis, ProgressPhoto
├── schemas/
│   └── ai.py                  ← Request/Response schemas
└── services/
    ├── ai_skin.py             ← Gemini Vision skin analysis
    ├── ai_tryon.py            ← MediaPipe face mesh + overlay
    ├── ai_scanner.py          ← Ingredient OCR + analysis
    └── ai_progress.py         ← Photo timeline tracking
```

## New API Endpoints

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| `POST` | `/api/v1/ai/skin-analysis` | Bearer | Upload ảnh → AI phân tích da |
| `GET` | `/api/v1/ai/skin-analysis/history` | Bearer | Lịch sử phân tích da |
| `POST` | `/api/v1/ai/try-on` | Bearer | Upload ảnh + chọn makeup → ảnh try-on |
| `POST` | `/api/v1/ai/scan-ingredient` | Bearer | Chụp nhãn sản phẩm → phân tích thành phần |
| `POST` | `/api/v1/ai/progress/photo` | Bearer | Upload ảnh tracking |
| `GET` | `/api/v1/ai/progress/timeline` | Bearer | Xem timeline before/after |

---

## Task 13: Skin Analysis (Gemini Vision)

**Mô tả:** User chụp ảnh khuôn mặt → gửi lên server → Gemini Vision phân tích → trả về JSON chẩn đoán da + gợi ý sản phẩm.

**Files:** `services/ai_skin.py`, `models/skin_analysis.py`, `schemas/ai.py`, `api/ai.py`, `tests/test_ai_skin.py`

**Model: `SkinAnalysis`**
```python
class SkinAnalysis(Base):
    __tablename__ = "skin_analyses"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=...)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))
    image_url: Mapped[str] = mapped_column(Text)
    skin_type: Mapped[str | None] = mapped_column(String(30))       # oily/dry/combo/normal/sensitive
    skin_score: Mapped[int | None] = mapped_column()                # 0-100
    concerns: Mapped[dict | None] = mapped_column(JSON)             # {"acne": 0.7, "wrinkles": 0.3, ...}
    recommendations: Mapped[dict | None] = mapped_column(JSON)      # {"products": [...], "routine": [...]}
    raw_analysis: Mapped[dict | None] = mapped_column(JSON)         # Full Gemini response
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
```

**Gemini Prompt Strategy:**
```python
SKIN_ANALYSIS_PROMPT = """
Analyze this facial photo as a professional dermatologist. Return JSON only:
{
  "skin_type": "oily|dry|combination|normal|sensitive",
  "skin_score": 0-100,
  "concerns": {
    "acne": 0.0-1.0,
    "wrinkles": 0.0-1.0,
    "dark_spots": 0.0-1.0,
    "pores": 0.0-1.0,
    "redness": 0.0-1.0,
    "dryness": 0.0-1.0,
    "oiliness": 0.0-1.0,
    "dark_circles": 0.0-1.0
  },
  "age_estimate": "20-25",
  "recommendations": [
    "Use gentle cleanser with salicylic acid",
    "Apply SPF 50 daily",
    ...
  ]
}
"""
```

---

## Task 14: Virtual Try-On (MediaPipe + PIL)

**Mô tả:** User chụp ảnh → chọn sản phẩm makeup (son, phấn, eyeliner...) → server overlay lên mặt bằng face mesh landmarks → trả ảnh kết quả.

**Files:** `services/ai_tryon.py`, `tests/test_ai_tryon.py`

**Cách hoạt động:**
1. MediaPipe Face Mesh → detect 468 landmarks trên khuôn mặt
2. Map makeup zones: lips (landmarks 61-67, 291-297), cheeks, eyes, eyebrows
3. PIL overlay makeup color/texture lên vùng tương ứng với alpha blending
4. Return processed image

**Makeup Types:**
- 💄 Lipstick — overlay color lên vùng môi
- 🌸 Blush — gradient color lên vùng má
- 👁️ Eyeshadow — color lên vùng mí mắt
- ✏️ Eyeliner — line dọc viền mắt

---

## Task 15: Before/After Progress Tracking

**Mô tả:** User chụp ảnh định kỳ → app lưu timeline → so sánh before/after + AI nhận xét tiến trình.

**Files:** `services/ai_progress.py`, `models/skin_analysis.py` (add `ProgressPhoto`), `tests/test_ai_progress.py`

**Model: `ProgressPhoto`**
```python
class ProgressPhoto(Base):
    __tablename__ = "progress_photos"
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=...)
    user_id: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"))
    image_url: Mapped[str] = mapped_column(Text)
    category: Mapped[str] = mapped_column(String(30))   # "front"|"left"|"right"
    notes: Mapped[str | None] = mapped_column(Text)
    skin_score: Mapped[int | None] = mapped_column()     # Auto from AI
    ai_comparison: Mapped[dict | None] = mapped_column(JSON)  # vs previous photo
    taken_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
```

**Flow:** Upload → Gemini so sánh ảnh mới vs ảnh cũ nhất → trả JSON { improvement_score, changes, tips }

---

## Task 16: Ingredient Scanner (OCR + Gemini)

**Mô tả:** User chụp ảnh nhãn sản phẩm → Gemini đọc thành phần → phân tích tốt/xấu cho loại da user → cảnh báo.

**Files:** `services/ai_scanner.py`, `tests/test_ai_scanner.py`

**Gemini Prompt Strategy:**
```python
INGREDIENT_PROMPT = """
Read the ingredient list from this product label image.
The user's skin type is: {skin_type}, concerns: {concerns}.

Return JSON:
{
  "product_name": "detected name or null",
  "ingredients": ["ingredient1", "ingredient2", ...],
  "analysis": {
    "good_for_you": [{"name": "Niacinamide", "benefit": "Brightening, pore minimizing"}],
    "caution": [{"name": "Fragrance", "risk": "May irritate sensitive skin"}],
    "harmful": [{"name": "Parabens", "risk": "Potential hormone disruption"}]
  },
  "overall_rating": "A|B|C|D|F",
  "verdict": "Good match for your skin type"
}
"""
```

---

## Sprint 2 Task Status

| Task | Description | Status |
|------|-------------|--------|
| 13 | Skin Analysis (Gemini Vision) | ✅ Done |
| 14 | ~~Virtual Try-On (MediaPipe)~~ → Client-side Flutter | ✅ Done (moved) |
| 15 | Before/After Progress Tracking | ✅ Done |
| 16 | Ingredient Scanner (OCR + Gemini) | ✅ Done |

> **37/37 tests passing** across all tasks (Sprint 1 + 2)

## Sprint 2 Dependencies (add to pyproject.toml)
```toml
"google-generativeai>=0.8.0",   # Already installed
"mediapipe>=0.10.0",
"Pillow>=10.0.0",
"opencv-python-headless>=4.9.0",
```

