import time
import json

_cache: dict[str, tuple[float, str]] = {}


class CacheService:
    async def get(self, key: str) -> dict | None:
        if key in _cache:
            expiry, data = _cache[key]
            if time.time() < expiry:
                return json.loads(data)
            del _cache[key]
        return None

    async def set(self, key: str, value: dict, ttl: int = 300):
        _cache[key] = (time.time() + ttl, json.dumps(value))

    async def delete(self, key: str):
        _cache.pop(key, None)
