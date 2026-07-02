from fastapi import APIRouter, HTTPException, Query
from ..pricing_engine import PRODUCTS, DEMAND_TODAY
from ..cache import invalidate_price
from ..models import SimulateResponse
from ..main import get_redis

router = APIRouter()

@router.post("/simulate/demand", response_model=SimulateResponse)
async def simulate_demand(product_id: str, units: int = Query(..., ge=0, le=10000)):
    if product_id not in PRODUCTS:
        raise HTTPException(404, f"Product {product_id} not found")
    DEMAND_TODAY[product_id] = units
    redis = get_redis()
    invalidated = False
    if redis:
        invalidated = await invalidate_price(redis, product_id)
    return SimulateResponse(product_id=product_id, units_sold_today=units, cache_invalidated=invalidated)
