import uuid
from app.infra.redis_client import get_redis

class DistributedLock:
    def __init__(self):
        self._tokens: dict[str, str] = {}

    async def try_lock(self, name: str, ttl_ms: int) -> bool:
        r = await get_redis()
        key = f"lock:{name}"
        token = str(uuid.uuid4())
        ok = await r.set(key, token, nx=True, px=ttl_ms)
        if ok:
            self._tokens[name] = token
            return True
        return False

    async def unlock(self, name: str) -> None:
        r = await get_redis()
        token = self._tokens.get(name)
        if not token:
            return
        key = f"lock:{name}"
        # best-effort compare-and-del via Lua
        script = """
        if redis.call('GET', KEYS[1]) == ARGV[1] then
            return redis.call('DEL', KEYS[1])
        else
            return 0
        end
        """
        await r.eval(script, 1, key, token)
        self._tokens.pop(name, None)
