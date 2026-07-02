from datetime import datetime
from typing import Optional, List
from .models import PriceResult, AppliedRule

PRODUCTS = {
    "P001": {"name": "Running Shoes", "base_price": 89.99, "category": "footwear"},
    "P002": {"name": "Yoga Mat", "base_price": 34.99, "category": "fitness"},
    "P003": {"name": "Water Bottle", "base_price": 24.99, "category": "accessories"},
    "P004": {"name": "Resistance Bands", "base_price": 19.99, "category": "fitness"},
    "P005": {"name": "Gym Bag", "base_price": 54.99, "category": "accessories"},
}
COMPETITOR_PRICES = {"P001": 79.99, "P002": 33.99, "P003": 25.99, "P004": 18.99, "P005": 58.99}
DEMAND_TODAY: dict = {"P001": 0, "P002": 0, "P003": 0, "P004": 0, "P005": 0}

class PricingEngine:
    def calculate_price(self, product_id: str, demand_today: int, competitor_price: Optional[float]) -> PriceResult:
        if product_id not in PRODUCTS:
            raise KeyError(f"Unknown product: {product_id}")
        product = PRODUCTS[product_id]
        base = product["base_price"]
        price = base
        applied: List[AppliedRule] = []
        weekday = datetime.now().weekday()
        if weekday >= 5:
            price = round(price * 1.20, 2)
            applied.append(AppliedRule(rule_id="weekend_surge", description="Weekend demand premium +20%", multiplier=1.20))
        hundreds = demand_today // 100
        if hundreds > 0:
            m = round(1 + 0.05 * hundreds, 4)
            price = round(price * m, 2)
            applied.append(AppliedRule(rule_id="demand_surge", description=f"{demand_today} units sold today (+{hundreds*5}%)", multiplier=m))
        if competitor_price is not None and competitor_price < base * 0.90:
            price = round(price * 0.90, 2)
            applied.append(AppliedRule(rule_id="competitor_discount", description=f"Competitor price ${competitor_price:.2f} below 90% of base (${base*0.90:.2f})", multiplier=0.90))
        return PriceResult(product_id=product_id, name=product["name"], base_price=base, current_price=price, applied_rules=applied)
