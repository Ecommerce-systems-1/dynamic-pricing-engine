from pydantic import BaseModel
from typing import List, Optional


class AppliedRule(BaseModel):
    rule_id: str
    description: str
    multiplier: float


class PriceResult(BaseModel):
    product_id: str
    name: str
    base_price: float
    current_price: float
    applied_rules: List[AppliedRule]
    cached: bool = False


class ProductSummary(BaseModel):
    product_id: str
    name: str
    base_price: float
    current_price: float
    applied_rules: List[str]


class ProductsResponse(BaseModel):
    products: List[ProductSummary]


class SimulateResponse(BaseModel):
    product_id: str
    units_sold_today: int
    cache_invalidated: bool