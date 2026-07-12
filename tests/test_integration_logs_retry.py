"""BUILD-SPEC §9 測試 12:retry 接受 pending(v1 獵洞 H4:crash window 孤兒);
success(含留痕型)一律 409 log_not_retryable。
"""
from decimal import Decimal

from app.repositories import customers, integration_logs, products


def test_retry_success_log_is_blocked(db, client):
    log = integration_logs.create_log(
        db, source_type="lead", source_id=1, action_type="lead.converted",
        target_type="customer", target_id=1, status="success",
    )
    db.commit()

    r = client.post(f"/integration-logs/{log.id}/retry")
    assert r.status_code == 409
    assert r.json()["detail"] == "log_not_retryable"


def test_retry_missing_log_returns_404(client):
    r = client.post("/integration-logs/999999/retry")
    assert r.status_code == 404


def test_retry_pending_orphan_log_is_executable(client, db):
    customer = customers.create_customer(db, type="company", name="pending log 測試")
    product = products.create_product(
        db, sku="RT-1", name="瓶J", list_price=Decimal("80.00"), current_stock=5
    )
    db.commit()

    client.post(
        "/orders",
        json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 1}], "custom": True},
    )

    # 模擬 crash window 孤兒 log:dispatch 早就成功了,但把它強制改回 pending
    log = integration_logs.list_logs(db)[0]
    log.status = "pending"
    db.commit()

    r = client.post(f"/integration-logs/{log.id}/retry")
    assert r.status_code == 200
    assert r.json()["status"] == "success"
