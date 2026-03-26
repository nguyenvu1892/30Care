import pytest
from httpx import AsyncClient, ASGITransport
from app.models.routine import Routine, UserRoutine, RoutineLog
from app.main import app
from app.database import Base, async_engine


# === RED: Model tests ===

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


def test_routine_log_fields():
    assert RoutineLog.__tablename__ == "routine_logs"
    assert hasattr(RoutineLog, "user_id")
    assert hasattr(RoutineLog, "routine_id")
    assert hasattr(RoutineLog, "completed_at")
    assert hasattr(RoutineLog, "notes")


# === RED: API tests ===

@pytest.fixture(autouse=True)
async def setup_database():
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest.mark.asyncio
async def test_list_routines_empty():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/api/v1/routines")
    assert response.status_code == 200
    assert response.json() == []
