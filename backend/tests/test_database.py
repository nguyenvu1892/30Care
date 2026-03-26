import pytest
from app.database import async_engine, AsyncSessionLocal, Base, get_db


def test_engine_created():
    """Verify async engine is created with PostgreSQL dialect."""
    assert async_engine is not None
    assert "postgresql" in str(async_engine.url)


def test_session_factory_exists():
    """Verify async session factory is configured."""
    assert AsyncSessionLocal is not None


def test_base_declarative():
    """Verify Base is a proper DeclarativeBase for ORM models."""
    assert hasattr(Base, "metadata")
    assert hasattr(Base, "__subclasses__")


def test_get_db_is_generator():
    """Verify get_db is an async generator dependency."""
    import inspect
    assert inspect.isasyncgenfunction(get_db)
