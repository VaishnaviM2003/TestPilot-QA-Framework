# tests/api/test_orders_api.py
"""
Covers:
- Arrange-Act-Assert with DB mutation then rollback
- Integration test with stored procedure
- Parametrization for quantity
"""
import pytest

@pytest.mark.integration
@pytest.mark.parametrize("qty", [1, 2])
def test_create_order_and_rollback(client, db_session, qty):
    # Arrange: pick first customer & product
    customers = client.get("/customers/").json()
    products = client.get("/products/").json()
    assert customers and products
    cust_id = customers[0]["id"]
    prod_id = products[0]["id"]

    # Baseline stock
    before = next(p for p in products if p["id"] == prod_id)["stock_qty"]

    # Act: create order
    resp = client.post("/orders/", json={"customer_id": cust_id, "product_id": prod_id, "qty": qty})
    assert resp.status_code == 201
    order = resp.json()
    assert order["id"] > 0
    assert order["order_total"] >= 0
    assert order["items"][0]["quantity"] == qty

    # Assert: stock decreased *within* transaction
    after_resp = client.get("/products/")
    after = next(p for p in after_resp.json() if p["id"] == prod_id)["stock_qty"]
    assert after == before - qty

    # Cleanup is automatic: db_session rolls back after test
