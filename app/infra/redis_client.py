import redis.asyncio as redis
from app.core.config import settings

_redis: redis.Redis | None = None

async def get_redis() -> redis.Redis:
    global _redis
    if _redis is None:
        _redis = redis.from_url(settings.redis_uri, encoding="utf-8", decode_responses=True)
    return _redis
