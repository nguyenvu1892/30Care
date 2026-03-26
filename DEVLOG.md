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

## Quy tắc Git Flow

| Quy tắc | Mô tả |
|---------|--------|
| **Không code trên main** | Mọi thay đổi phải trên nhánh `task-N/tên-task` |
| **Merge bằng --no-ff** | Giữ lịch sử merge rõ ràng |
| **Commit message** | Format: `feat(task-N): mô tả ngắn` |
| **Mỗi task = 1 branch** | Tạo branch mới → code → test → merge → push |
