# tests/api/test_products_api.py
"""
Covers:
- Simple GET endpoint
- Markers and db access
"""
import pytest

@pytest.mark.db
def test_list_products(client):
    resp = client.get("/products/")
    assert resp.status_code == 200
    data = resp.json()
    assert isinstance(data, list)
    # Optional smoke check: ensure seeded products exist
    assert len(data) >= 1
