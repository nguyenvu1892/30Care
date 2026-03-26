import pytest
from app.services.cache import CacheService


@pytest.mark.asyncio
async def test_cache_set_and_get():
    service = CacheService()
    await service.set("test_key", {"name": "test_value"}, ttl=10)
    result = await service.get("test_key")
    assert result == {"name": "test_value"}


@pytest.mark.asyncio
async def test_cache_get_missing():
    service = CacheService()
    result = await service.get("nonexistent_key")
    assert result is None


@pytest.mark.asyncio
async def test_cache_delete():
    service = CacheService()
    await service.set("delete_me", {"data": 1})
    await service.delete("delete_me")
    result = await service.get("delete_me")
    assert result is None
