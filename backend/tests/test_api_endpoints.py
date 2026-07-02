import pytest, json
from unittest.mock import AsyncMock, patch
from fastapi.testclient import TestClient
@pytest.fixture
def client_no_redis():
    mock = AsyncMock()
    mock.get.return_value = None
    mock.setex.return_value = True
    mock.delete.return_value = 1
    with patch("app.main._redis_client", mock), patch("app.routers.prices.get_redis", return_value=mock), patch("app.routers.simulate.get_redis", return_value=mock):
        from app.main import app
        with TestClient(app) as c: yield c
def test_health(client_no_redis):
    r = client_no_redis.get("/health"); assert r.status_code == 200
def test_get_price_valid(client_no_redis):
    r = client_no_redis.get("/price?product_id=P002"); assert r.status_code == 200
    d = r.json(); assert d["product_id"] == "P002" and "current_price" in d
def test_get_price_invalid(client_no_redis):
    r = client_no_redis.get("/price?product_id=P999"); assert r.status_code == 404
def test_get_price_missing_param(client_no_redis):
    r = client_no_redis.get("/price"); assert r.status_code == 422
def test_simulate_demand(client_no_redis):
    r = client_no_redis.post("/simulate/demand?product_id=P003&units=150"); assert r.status_code == 200
    assert r.json()["units_sold_today"] == 150
def test_simulate_invalid_product(client_no_redis):
    r = client_no_redis.post("/simulate/demand?product_id=P999&units=50"); assert r.status_code == 404
def test_get_products(client_no_redis):
    r = client_no_redis.get("/products"); assert r.status_code == 200
    ids = {p["product_id"] for p in r.json()["products"]}
    assert ids == {"P001","P002","P003","P004","P005"}
