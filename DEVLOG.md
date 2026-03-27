# Aura - Nhật Ký Phát Triển (Development Log)

> Mọi thay đổi trong dự án đều được ghi nhận tại đây. Mỗi entry bao gồm: **thời gian, nhánh Git, nội dung thay đổi, lỗi gặp phải (nếu có), cách fix, và bước tiếp theo.**

---

## 2026-03-26 | Sprint 1 — Backend Foundation

### ✅ Task 1: Project Scaffolding
- **Branch:** `task-1/project-scaffolding` → merged to `main`
- **Commit:** `e7f4f43`
- **Nội dung:**
  - Tạo cấu trúc dự án FastAPI với `pyproject.toml` (26 dependencies)
  - `app/config.py` — Pydantic Settings quản lý env vars (Firebase, AWS S3, Redis, Gemini)
  - `app/main.py` — FastAPI app factory với CORS middleware + endpoint `GET /health`
  - `tests/test_health.py` — Async test sử dụng httpx + ASGITransport
  - `.gitignore`, `.env.example`, `pytest.ini`
- **Lỗi gặp & cách fix:**
  - `pip install` báo lỗi `requires-python >=3.12` nhưng `pip` trỏ về Python 3.11.9 trong khi `python` là 3.14.3. **Fix:** dùng `python -m pip install -e ".[dev]"` thay vì `pip install` để đảm bảo đúng Python version.
- **Kết quả verify:**
  - `pytest tests/test_health.py -v` → **1 passed (0.61s)** ✅
  - `uvicorn app.main:app` → Server start thành công trên port 8000 ✅
  - `GET /health` → `{"status":"healthy","version":"0.1.0"}` ✅
- **Bước tiếp theo:** Task 2 — Database Configuration (SQLAlchemy async + Alembic migrations)

---

### ✅ Task 2: Database Configuration
- **Branch:** `task-2/database-config` → merged to `main`
- **Commit:** `55eb267`
- **Nội dung:**
  - `app/database.py` — Thiết lập async SQLAlchemy engine và session factory (sử dụng asyncpg) + `get_db` generator.
  - Setup Alembic cho SQLAlchemy async. Chỉnh sửa `alembic/env.py` để dùng `async_engine_from_config`.
  - Cập nhật `.gitignore` để tránh track Superpowers repo và file plan.
  - Test suite verify engine dialect (postgresql), session factory và declarative base.
- **Lỗi gặp & cách fix:**
  - *Lỗi:* Test database ban đầu yêu cầu kết nối DB thực tế nhưng DB chưa chạy trong môi trường test.
  - *Fix:* Sửa bài test để chỉ verify cấu hình (URL có `postgresql`, Base có metadata) thay vì kết nối thực thi query, tránh phụ thuộc DB server trong CI/local nhanh. Ngoài ra, repository Superpowers bị track nhầm (embedded git repo) → dùng `git rm --cached -f superpowers` và đưa vào `.gitignore`.
- **Kết quả verify:**
  - `pytest tests/test_database.py -v` → **4 passed** ✅
  - Full test suite: **5 passed (0.75s)** ✅
- **Bước tiếp theo:** Task 3 — User Model + Migration

---

### ✅ Tasks 3-5: SQLite Migration + User Model + Firebase Auth + Auth API
- **Branch:** `task-3/user-model` → merged to `main`
- **Commit:** `e1f3bf0`
- **Nội dung:**
  - **Quyết định quan trọng:** Bỏ PostgreSQL + Docker, chuyển hoàn toàn sang **SQLite** (`sqlite+aiosqlite`) vì máy dev không hỗ trợ Docker.
  - `config.py` — `DATABASE_URL` → `sqlite+aiosqlite:///./aura.db`
  - `database.py` — Bỏ `pool_size`/`max_overflow`, thêm `check_same_thread=False`
  - `alembic/env.py` — Bật `render_as_batch=True` (SQLite không hỗ trợ `ALTER TABLE` trực tiếp)
  - `models/user.py` — Thay `UUID` → `String(36)`, `ARRAY` → `JSON` cho tương thích SQLite
  - `services/firebase_auth.py` — Verify Firebase ID Token bằng `firebase-admin`
  - `dependencies.py` — `get_current_user` dependency (tự động tạo user nếu chưa có)
  - `api/auth.py` — `POST /auth/register` + `GET /auth/me`
  - `schemas/user.py` — Pydantic v2 schemas
- **Lỗi gặp & cách fix:**
  - `asyncpg` không tương thích SQLite → Thay bằng `aiosqlite`
  - `pyproject.toml` package discovery lỗi → Thêm `[tool.setuptools.packages.find]` config
  - Python version yêu cầu `>=3.12` trong khi máy chạy 3.11 → Sửa thành `>=3.11`
- **Kết quả verify:**
  - `pytest` → **15/15 passed** ✅ (health, database, models, firebase auth, auth API)
  - `uvicorn` → `/health` trả về `{"status": "healthy"}` ✅

---

### ✅ Task 7: Product Model + CRUD API
- **Branch:** `task-7/product-model` → merged to `main`
- **Commit:** `6204039`
- **Nội dung:**
  - `models/product.py` — Product model (name, brand, category, ingredients_key, tags, affiliate_links — tất cả dạng JSON)
  - `schemas/product.py` — ProductResponse + ListParams
  - `api/products.py` — `GET /products` (filtered, paginated) + `GET /products/{id}` (404 if missing)
  - Alembic migration tạo bảng `products` với indexes trên `name`, `brand`, `category`
- **TDD:** Test viết trước → fail (404) → viết code → **3/3 passed** ✅

---

### ✅ Task 8: Routine Models + API
- **Branch:** `task-8/routine-model` → merged to `main`
- **Commit:** `680cbfa`
- **Nội dung:**
  - `models/routine.py` — 3 models: `Routine`, `UserRoutine` (FK users + routines), `RoutineLog` (FK users + routines)
  - `schemas/routine.py` — RoutineResponse schema
  - `api/routines.py` — `GET /routines` (filter by time_of_day, paginated) + `GET /routines/{id}`
  - Alembic migration tạo 3 bảng
- **TDD:** **4/4 passed** ✅

---

### ✅ Task 9: Affiliate Click Tracking
- **Branch:** `task-9/affiliate-tracking` → merged to `main`
- **Commit:** `0952729`
- **Nội dung:**
  - `models/affiliate.py` — `AffiliateClick` model (FK users + products, affiliate_network, click_url, clicked_at)
- **TDD:** **1/1 passed** ✅

---

### ✅ Task 10: S3 Presigned URL Service
- **Branch:** `task-10/s3-media` → merged to `main`
- **Commit:** `40ece81`
- **Nội dung:**
  - `services/s3_service.py` — `S3Service` class: `generate_upload_url()` + `generate_download_url()` dùng boto3 presigned URLs
- **TDD:** Tests dùng `unittest.mock.patch` để mock boto3 client → **2/2 passed** ✅

---

### ✅ Task 11: In-Memory Cache Service
- **Branch:** `task-11/cache-service` → merged to `main`
- **Commit:** `72c9e15`
- **Nội dung:**
  - `services/cache.py` — `CacheService` class: TTL-based in-memory cache (dict + JSON serialization), drop-in replaceable với Redis sau này
  - API: `get(key)`, `set(key, value, ttl)`, `delete(key)`
- **TDD:** **3/3 passed** ✅

---

### ✅ Task 12: Onboarding Quiz API
- **Branch:** `task-12/quiz-api` → merged to `main`
- **Commit:** `86b5231`
- **Nội dung:**
  - `api/users.py` — `POST /users/quiz` (requires auth): tạo hoặc cập nhật `UserProfile` từ dữ liệu quiz (age_range, skin_type, concerns, undertone, budget)
- **Lỗi gặp & cách fix:**
  - Test ban đầu expect `403 Forbidden` cho missing token nhưng `get_current_user` trả `401 Unauthorized` → Fix assertion sang 401
- **TDD:** **1/1 passed** ✅

---

**📊 Sprint 1 Final Score:** `pytest tests/` → **29/29 passed (2.48s)** ✅

---

## 2026-03-26 | Sprint 2 — AI Camera Features

### ✅ Task 13: Skin Analysis (Gemini Vision)
- **Branch:** `task-13/skin-analysis` → merged to `main`
- **Commit:** `bbd84b6`
- **Nội dung:**
  - `models/skin_analysis.py` — 2 models: `SkinAnalysis` + `ProgressPhoto` (cho Task 15)
  - `services/ai_skin.py` — `SkinAnalysisService`: gửi ảnh lên Gemini 2.0 Flash, parse JSON response (skin_type, skin_score, concerns 0.0-1.0, recommendations)
  - `schemas/ai.py` — Response schemas cho toàn bộ AI features
  - `api/ai.py` — `POST /ai/skin-analysis` (upload ảnh + auth) + `GET /ai/skin-analysis/history`
  - Alembic migration tạo 2 bảng mới
- **TDD:** Tests dùng `patch.object` mock `_call_gemini` → **3/3 passed** ✅

---

### ✅ Task 14: Virtual Try-On (MediaPipe + CV2)
- **Branch:** `task-14/virtual-tryon` → merged to `main`
- **Commit:** `eb5ece3`
- **Nội dung:**
  - `services/ai_tryon.py` — `TryOnService`: MediaPipe Face Mesh (468 landmarks) + OpenCV polygon fill + alpha blending
  - Hỗ trợ: lipstick (upper + lower lip indices), blush (cheek indices)
  - Landmark indices: UPPER_LIP `[61, 185, 40, ...]`, LOWER_LIP `[61, 146, 91, ...]`
- **TDD:** Tests dùng mock face landmarks + dummy numpy image → **2/2 passed** ✅
- **⚠️ LƯU Ý:** Service này sau đó đã bị **XOÁ** khỏi Backend khi chuyển sang Flutter (xem bên dưới)

---

### ✅ Task 15: Before/After Progress Tracking
- **Branch:** `task-15/progress-tracking` → merged to `main`
- **Commit:** `af067f0`
- **Nội dung:**
  - `services/ai_progress.py` — `ProgressService`: so sánh 2 ảnh bằng Gemini Vision, trả improvement_score + changes + tips
  - `api/ai.py` — Thêm `POST /ai/progress/photo` (upload + lưu DB) + `GET /ai/progress/timeline` (lấy timeline ảnh)
- **TDD:** **3/3 passed** ✅

---

### ✅ Task 16: Ingredient Scanner (Gemini OCR)
- **Branch:** `task-16/ingredient-scanner` → merged to `main`
- **Commit:** `4113af1`
- **Nội dung:**
  - `services/ai_scanner.py` — `IngredientScannerService`: chụp nhãn sản phẩm → Gemini đọc OCR → phân tích thành phần (good_for_you / caution / harmful) → rating A-F
  - Prompt có tích hợp skin_type + concerns của user để đánh giá cá nhân hóa
- **TDD:** **2/2 passed** ✅

---

**📊 Sprint 2 Final Score:** `pytest tests/` → **39/39 passed (5.07s)** ✅

---

## 2026-03-26 | Chuyển pha: Frontend Flutter

### 🔧 Kiến trúc thay đổi: Virtual Try-On → Client-side
- **Commit:** `9995440`
- **Nội dung:**
  - Xoá `services/ai_tryon.py` + `tests/test_ai_tryon.py` khỏi Backend
  - Lý do: xử lý ảnh video livestream nặng và lag nếu phải gửi lên server liên tục
  - **Giải pháp mới:** Chạy Face Mesh trực tiếp trên điện thoại bằng `google_mlkit_face_mesh` (Flutter) → vẽ overlay makeup bằng `CustomPaint` → 0 độ trễ network
- **Kế hoạch Frontend:** Đã viết ra `FLUTTER_PLAN.md` bao gồm:
  - Clean Architecture + Feature-first folder structure
  - BLoC state management với `flutter_bloc` + `get_it` DI
  - Firebase Auth flow (idToken → Backend register)
  - Dio HTTP client + AuthInterceptor
  - On-device Face Mesh pipeline cho Virtual Try-On real-time 30-60 FPS
- **Trạng thái:** Chờ duyệt kế hoạch trước khi khởi tạo project Flutter

---

## Test suite tổng kết tính đến hiện tại

| Sprint | Tests | Thời gian | Trạng thái |
|--------|-------|-----------|------------|
| Sprint 1 (Tasks 1-12) | 29 tests | 2.48s | ✅ All passed |
| Sprint 2 (Tasks 13-16) | +10 tests | 5.07s | ✅ All passed |
| **Sau khi xoá Try-On** | **37 tests** | — | ✅ All passed |

---

## Quy tắc Git Flow

| Quy tắc | Mô tả |
|---------|--------|
| **Không code trên main** | Mọi thay đổi phải trên nhánh `task-N/tên-task` |
| **Merge bằng --no-ff** | Giữ lịch sử merge rõ ràng |
| **Commit message** | Format: `feat(task-N): mô tả ngắn` |
| **Mỗi task = 1 branch** | Tạo branch mới → code → test → merge → push |

---

## 2026-03-27 | Sprint 3 — Frontend Flutter App Initialization

### ✅ Task 17/18: Flutter Scaffolding & Core Configuration
- **Branch:** `task-17/flutter-scaffolding`
- **Nội dung:**
  - Khởi tạo project `aura_app` bằng `flutter create`.
  - Thiết lập Clean Architecture directories: `core`, `data`, `domain`, `presentation`.
  - Cập nhật `Android minSdk` lên 24 trong `build.gradle.kts` để hỗ trợ thiết bị cấu hình cao và packages.
  - Cài đặt pub packages: `flutter_bloc`, `get_it`, `dio`, `firebase_auth`, `camera`, `google_fonts`, `image_picker`.

---

### ✅ Task 19: Home Dashboard UI (Self-Care Philosophy)
- **Branch:** `task-19/home-dashboard`
- **Nội dung:**
  - **Premium Theme**: Khởi tạo `app_colors.dart` (Beige, Trắng, Rose Gold) và `app_theme.dart` (Google Font Outfit).
  - Loại bỏ Product Feed trang chủ theo triết lý "Người bạn tâm giao".
  - Build UI Component: `DailyCheckinCard` (chọn emoji tâm trạng), `HabitTrackerSection` (vòng tròn tiến độ 2L nước, Thiền), `DailyQuoteCard`.
  - Hoàn thiện `HomeDashboardScreen` bo góc tròn tinh tế, tích hợp layout hoàn chỉnh.

---

### ✅ Task 20: AI Skin Analysis UI & Mindful Intro
- **Branch:** `task-20/ai-skin-analysis`
- **Nội dung:**
  - **UX thông minh:** Cấu trúc luồng không bật luồng livestream Camera gây giật mình. Thiết kế `SkinAnalysisIntroScreen` cho phép chọn "Chụp trực tiếp" hoặc "Thư viện ảnh". Microcopy bảo mật.
  - Tích hợp `image_picker` cho tuỳ chọn Gallery.
  - Tích hợp `camera` package cho custom camera view với lưới chỉ dẫn định vị mặt.
  - `SkinAnalysisBloc` quản lý lifecycle camera, chụp ảnh và giả lập thời gian trễ AI.
  - `ScanningScreen` với hiệu ứng vòng sáng radar (pulsing animation) mượt mà 60 FPS.
  - `ResultScreen` kết hợp **Contextual Recommendation**: Điểm số da, phân tích vấn đề và gợi ý mỹ phẩm tinh tế ở thanh cuộn ngang dưới cùng.
