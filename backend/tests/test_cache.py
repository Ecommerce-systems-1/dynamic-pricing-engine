import pytest, json
from unittest.mock import AsyncMock
from app.cache import get_cached_price, set_cached_price, invalidate_price
@pytest.fixture
def mr(): return AsyncMock()
@pytest.mark.asyncio
async def test_get_hit(mr):
    mr.get.return_value = json.dumps({"current_price": 89.99}).encode()
    r = await get_cached_price(mr, "P001")
    assert r["current_price"] == 89.99
@pytest.mark.asyncio
async def test_get_miss(mr):
    mr.get.return_value = None
    assert await get_cached_price(mr, "P001") is None
@pytest.mark.asyncio
async def test_set(mr):
    await set_cached_price(mr, "P001", {"current_price": 107.99})
    mr.setex.assert_called_once()
@pytest.mark.asyncio
async def test_invalidate(mr):
    mr.delete.return_value = 1
    assert await invalidate_price(mr, "P001") is True
@pytest.mark.asyncio
async def test_invalidate_miss(mr):
    mr.delete.return_value = 0
    assert await invalidate_price(mr, "P999") is False
