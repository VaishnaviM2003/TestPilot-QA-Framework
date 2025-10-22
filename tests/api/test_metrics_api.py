# tests/api/test_metrics_api.py
"""
Covers:
- SQL group functions, date functions via API
"""
import pytest

def test_metrics_summary(client):
    resp = client.get("/metrics/summary")
    assert resp.status_code == 200
    data = resp.json()
    for key in ["total_customers","total_products","total_orders","revenue_total","avg_order_value"]:
        assert key in data

def test_orders_by_day(client):
    resp = client.get("/metrics/orders-by-day?days=14")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)

def test_top_products(client):
    resp = client.get("/metrics/top-products?limit=5")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)
