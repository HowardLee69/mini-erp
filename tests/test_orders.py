"""BUILD-SPEC §9 測試 1-4:下單防超賣 + 價格快照 + 重複品項擋 422。"""
from decimal import Decimal

from sqlalchemy import update

from app.models import Product
from app.repositories import customers, orders as order_repo, products


def test_place_order_deducts_stock_and_snapshots_price(client, db):
    customer = customers.create_customer(db, type="individual", name="測試客戶")
    product = products.create_product(
        db, sku="T-1", name="瓶A", list_price=Decimal("100.00"), current_stock=10
    )
    db.commit()

    r = client.post(
        "/orders",
        json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 3}]},
    )
    assert r.status_code == 201
    order_id = r.json()["id"]
    assert r.json()["total_amount"] == "300.00"
    assert products.get_product(db, product.id).current_stock == 7

    items = order_repo.get_order_items(db, order_id)
    assert items[0].unit_price == Decimal("100.00")

    # 之後調漲定價,舊單的 unit_price 快照不受影響
    db.execute(update(Product).where(Product.id == product.id).values(list_price=Decimal("999.00")))
    db.commit()
    assert order_repo.get_order_items(db, order_id)[0].unit_price == Decimal("100.00")


def test_insufficient_stock_returns_409_with_no_residue(client, db):
    customer = customers.create_customer(db, type="individual", name="測試客戶2")
    product = products.create_product(
        db, sku="T-2", name="瓶B", list_price=Decimal("50.00"), current_stock=2
    )
    db.commit()

    r = client.post(
        "/orders",
        json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 999}]},
    )
    assert r.status_code == 409
    assert r.json()["detail"] == "insufficient_stock"
    assert order_repo.list_orders(db) == []
    assert products.get_product(db, product.id).current_stock == 2


def test_second_order_gets_409_once_stock_exhausted(client, db):
    customer = customers.create_customer(db, type="individual", name="測試客戶3")
    product = products.create_product(
        db, sku="T-3", name="瓶C", list_price=Decimal("50.00"), current_stock=5
    )
    db.commit()

    r1 = client.post(
        "/orders", json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 5}]}
    )
    assert r1.status_code == 201

    r2 = client.post(
        "/orders", json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 1}]}
    )
    assert r2.status_code == 409
    assert r2.json()["detail"] == "insufficient_stock"


def test_nonexistent_product_returns_422_with_no_residue(client, db):
    customer = customers.create_customer(db, type="individual", name="測試客戶5")
    db.commit()

    r = client.post(
        "/orders",
        json={"customer_id": customer.id, "items": [{"product_id": 999999, "qty": 1}]},
    )
    assert r.status_code == 422
    assert r.json()["detail"] == "product_not_found: 999999"
    assert order_repo.list_orders(db) == []


def test_duplicate_product_id_in_items_returns_422(client, db):
    customer = customers.create_customer(db, type="individual", name="測試客戶4")
    product = products.create_product(
        db, sku="T-4", name="瓶D", list_price=Decimal("50.00"), current_stock=10
    )
    db.commit()

    r = client.post(
        "/orders",
        json={
            "customer_id": customer.id,
            "items": [{"product_id": product.id, "qty": 1}, {"product_id": product.id, "qty": 2}],
        },
    )
    assert r.status_code == 422
