"""BUILD-SPEC §9 測試 5:webhook 冪等 + 訂單標記已付款。"""
from decimal import Decimal

from app.repositories import customers, orders as order_repo, payments as payment_repo, products


def test_webhook_idempotent_and_marks_order_paid(client, db):
    customer = customers.create_customer(db, type="individual", name="webhook測試客戶")
    product = products.create_product(
        db, sku="WH-1", name="瓶E", list_price=Decimal("100.00"), current_stock=10
    )
    db.commit()
    order = client.post(
        "/orders", json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 1}]}
    ).json()

    payload = {
        "gateway_txn_id": "wh-test-1",
        "order_id": order["id"],
        "amount": "100.00",
        "method": "credit_card",
        "paid_at": "2026-07-12T00:00:00Z",
    }
    r1 = client.post("/webhooks/payment", json=payload)
    assert r1.status_code == 200
    assert r1.json() == {"status": "ok"}

    r2 = client.post("/webhooks/payment", json=payload)
    assert r2.status_code == 200
    assert r2.json() == {"status": "duplicate"}

    assert len(payment_repo.list_payments(db)) == 1
    assert order_repo.get_order(db, order["id"]).status == "paid"
