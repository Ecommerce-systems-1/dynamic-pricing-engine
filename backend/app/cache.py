import json
from typing import Optional
_PREFIX, DEFAULT_TTL = "price", 60
def _key(product_id): return f"{_PREFIX}:{product_id}"
async def get_cached_price(r, pid):
    raw = await r.get(_key(pid))
    return json.loads(raw) if raw else None
async def set_cached_price(r, pid, data, ttl=DEFAULT_TTL):
    await r.setex(_key(pid), ttl, json.dumps(data))
async def invalidate_price(r, pid):
    return (await r.delete(_key(pid))) > 0
