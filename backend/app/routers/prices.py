from fastapi import APIRouter, HTTPException
from ..pricing_engine import PricingEngine, PRODUCTS, COMPETITOR_PRICES, DEMAND_TODAY
from ..cache import get_cached_price, set_cached_price
from ..models import PriceResult, ProductsResponse, ProductSummary
from ..main import get_redis

router = APIRouter()
_engine = PricingEngine()

@router.get("/price", response_model=PriceResult)
async def get_price(product_id: str):
    if product_id not in PRODUCTS:
        raise HTTPException(404, f"Product {product_id} not found")
    redis = get_redis()
    if redis:
        cached = await get_cached_price(redis, product_id)
        if cached:
            return PriceResult(**{**cached, "cached": True})
    result = _engine.calculate_price(product_id, demand_today=DEMAND_TODAY.get(product_id, 0), competitor_price=COMPETITOR_PRICES.get(product_id))
    if redis:
        await set_cached_price(redis, product_id, result.model_dump())
    return result

@router.get("/products", response_model=ProductsResponse)
async def get_products():
    redis = get_redis()
    summaries = []
    for pid in PRODUCTS:
        cached = None
        if redis:
            cached = await get_cached_price(redis, pid)
        if cached:
            r = PriceResult(**{**cached, "cached": True})
        else:
            r = _engine.calculate_price(pid, demand_today=DEMAND_TODAY.get(pid, 0), competitor_price=COMPETITOR_PRICES.get(pid))
            if redis:
                await set_cached_price(redis, pid, r.model_dump())
        summaries.append(ProductSummary(product_id=pid, name=r.name, base_price=r.base_price, current_price=r.current_price, applied_rules=[x.rule_id for x in r.applied_rules]))
    return ProductsResponse(products=summaries)
