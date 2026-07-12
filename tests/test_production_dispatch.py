"""BUILD-SPEC §9 測試 8:客製單每 item 一批;monkeypatch 逼 dispatch 失敗 → order 仍成立
+ log=failed;retry 成功;直接重跑底層函式驗證冪等(不重複建批)。
"""
from decimal import Decimal

from app.repositories import customers, integration_logs, production as production_repo, products
from app.services import production as production_service


def test_custom_order_dispatch_fails_then_retry_is_idempotent(client, db, monkeypatch):
    customer = customers.create_customer(db, type="company", name="客製測試公司")
    product_1 = products.create_product(
        db, sku="CD-1", name="瓶G1", list_price=Decimal("100.00"), current_stock=10
    )
    product_2 = products.create_product(
        db, sku="CD-2", name="瓶G2", list_price=Decimal("50.00"), current_stock=10
    )
    db.commit()

    def boom(db_arg, order_id_arg):
        raise RuntimeError("boom")

    monkeypatch.setattr(production_service, "create_batches_for_order", boom)

    r = client.post(
        "/orders",
        json={
            "customer_id": customer.id,
            "items": [{"product_id": product_1.id, "qty": 2}, {"product_id": product_2.id, "qty": 1}],
            "custom": True,
        },
    )
    assert r.status_code == 201  # 訂單不受下游失敗牽連
    order_id = r.json()["id"]

    logs = integration_logs.list_logs(db)
    assert len(logs) == 1
    log = logs[0]
    assert log.status == "failed"
    assert production_repo.exists_for_order(db, order_id) is False

    monkeypatch.undo()  # 恢復真正的函式

    r2 = client.post(f"/integration-logs/{log.id}/retry")
    assert r2.status_code == 200
    assert r2.json()["status"] == "success"

    batches = [b for b in production_repo.list_production_batches(db) if b.order_id == order_id]
    assert len(batches) == 2  # 每 item 一批

    # 直接重跑底層函式,驗證冪等——不會建出第二套
    production_service.create_batches_for_order(db, order_id)
    db.commit()
    batches_after = [b for b in production_repo.list_production_batches(db) if b.order_id == order_id]
    assert len(batches_after) == 2


def test_create_production_batch_rejects_order_id(client, db):
    product = products.create_product(
        db, sku="CD-3", name="瓶G3", list_price=Decimal("80.00"), current_stock=10
    )
    db.commit()

    r = client.post(
        "/production-batches",
        json={
            "product_id": product.id,
            "quantity": 1,
            "formula_version": "v1",
            "batch_date": "2026-07-12",
            "order_id": 1,
        },
    )
    assert r.status_code == 422
    assert r.json()["detail"] == "custom_batches_created_via_order_flow"
    assert production_repo.list_production_batches(db) == []
