import pytest
from freezegun import freeze_time
from app.pricing_engine import PricingEngine
@pytest.fixture
def engine(): return PricingEngine()
def test_instantiates(engine): assert engine
def test_calculate_price_returns_result(engine):
    r = engine.calculate_price("P002", demand_today=0, competitor_price=None)
    assert hasattr(r, "current_price") and hasattr(r, "applied_rules")
def test_weekend_surge(engine):
    with freeze_time("2024-01-06"):
        r = engine.calculate_price("P001", 0, None)
    assert r.current_price == pytest.approx(89.99 * 1.20, rel=1e-3)
    assert "weekend_surge" in [x.rule_id for x in r.applied_rules]
def test_demand_surge(engine):
    r = engine.calculate_price("P002", 250, None)
    assert r.current_price == pytest.approx(34.99 * 1.10, rel=1e-3)
def test_competitor_discount(engine):
    r = engine.calculate_price("P001", 0, 79.99)
    assert r.current_price == pytest.approx(89.99 * 0.90, rel=1e-3)
def test_combined(engine):
    with freeze_time("2024-01-06"):
        r = engine.calculate_price("P002", 100, None)
    assert r.current_price == pytest.approx(34.99 * 1.20 * 1.05, rel=1e-3)
    assert len(r.applied_rules) == 2
def test_invalid_product(engine):
    with pytest.raises(KeyError): engine.calculate_price("P999", 0, None)
def test_demand_surge_boundary(engine):
    r = engine.calculate_price("P003", 100, None)
    assert r.current_price == pytest.approx(24.99 * 1.05, rel=1e-3)
def test_no_demand_surge_at_zero(engine):
    r = engine.calculate_price("P003", 0, None)
    assert "demand_surge" not in [x.rule_id for x in r.applied_rules]
def test_competitor_no_discount(engine):
    r = engine.calculate_price("P003", 0, 25.99)
    assert "competitor_discount" not in [x.rule_id for x in r.applied_rules]
