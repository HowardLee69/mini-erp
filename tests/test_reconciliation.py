"""BUILD-SPEC §9 測試 9:對帳 job 至少各分類出 1 筆 underpaid/orphan_payment/unpaid_order。"""
from datetime import datetime, timezone
from decimal import Decimal

from app.repositories import customers, payments as payment_repo, products
from app.repositories import reconciliation as reconciliation_repo
from app.services import reconciliation as reconciliation_service


def test_reconciliation_classifies_underpaid_orphan_and_unpaid(client, db):
    customer = customers.create_customer(db, type="individual", name="對帳測試")
    product = products.create_product(
        db, sku="REC-1", name="瓶H", list_price=Decimal("100.00"), current_stock=20
    )
    db.commit()

    order_underpaid = client.post(
        "/orders", json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 2}]}
    ).json()
    client.post(
        "/webhooks/payment",
        json={
            "gateway_txn_id": "rec-1",
            "order_id": order_underpaid["id"],
            "amount": "100.00",
            "method": "cc",
            "paid_at": "2026-07-12T00:00:00Z",
        },
    )

    client.post(  # 保持 pending,不付款
        "/orders", json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 1}]}
    )

    payment_repo.insert_if_new(
        db, gateway_txn_id="rec-orphan", order_id=None, amount=Decimal("50.00"),
        method="cc", paid_at=datetime.now(timezone.utc),
    )
    db.commit()

    reconciliation_service.run_reconciliation(db)

    statuses = {r.diff_status for r in reconciliation_repo.list_records(db)}
    assert "underpaid" in statuses
    assert "orphan_payment" in statuses
    assert "unpaid_order" in statuses
