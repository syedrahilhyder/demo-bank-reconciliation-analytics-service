import httpx
from tenacity import retry, stop_after_attempt, wait_exponential_jitter

def client() -> httpx.AsyncClient:
    # create per-request in services, but keep this helper for consistent defaults
    return httpx.AsyncClient(timeout=2.5, headers={"content-type": "application/json"})

@retry(stop=stop_after_attempt(3), wait=wait_exponential_jitter(initial=0.2, max=1.5))
async def get_json(url: str, params: dict | None = None) -> dict:
    async with client() as c:
        r = await c.get(url, params=params)
        r.raise_for_status()
        return r.json()

@retry(stop=stop_after_attempt(3), wait=wait_exponential_jitter(initial=0.2, max=1.5))
async def post_json(url: str, payload: dict) -> dict:
    async with client() as c:
        r = await c.post(url, json=payload)
        r.raise_for_status()
        return r.json() if r.text else {}
