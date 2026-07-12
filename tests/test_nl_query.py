"""BUILD-SPEC §9 測試 11 + §13 F6:/nl-query 用假 LLM——合法 SELECT 序列化正確;
DELETE/多語句被擋;日期欄位序列化;CTE 夾寫入被 RO role 擋下(回歸測試)。
"""
from datetime import datetime
from decimal import Decimal

from app.infra.llm import get_llm_client
from app.main import app
from app.repositories import customers, orders as order_repo, products


class _FakeClient:
    def __init__(self, sql):
        self.sql = sql

    def generate_sql(self, question, schema_doc):
        return self.sql


def _with_fake_llm(sql, question, client):
    app.dependency_overrides[get_llm_client] = lambda: _FakeClient(sql)
    try:
        return client.post("/nl-query", json={"question": question})
    finally:
        app.dependency_overrides.pop(get_llm_client, None)


def test_nl_query_valid_select_ok_and_serializes_decimal(client, db):
    product = products.create_product(
        db, sku="NL-1", name="瓶I", list_price=Decimal("199.50"), current_stock=5
    )
    db.commit()

    r = _with_fake_llm(f"SELECT sku, list_price FROM products WHERE id = {product.id}", "查價格", client)

    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["rows"] == [{"sku": "NL-1", "list_price": "199.50"}]


def test_nl_query_delete_blocked_and_data_untouched(client, db):
    customers.create_customer(db, type="individual", name="不該被砍")
    db.commit()

    r = _with_fake_llm("DELETE FROM customers", "砍光顧客", client)

    assert r.status_code == 200
    assert r.json()["status"] == "failed"
    assert len(customers.list_customers(db)) == 1


def test_nl_query_multi_statement_blocked(client):
    r = _with_fake_llm("SELECT 1; SELECT 2", "兩句", client)

    assert r.status_code == 200
    assert r.json()["status"] == "failed"


def test_nl_query_serializes_datetime_field(client, db):
    customer = customers.create_customer(db, type="individual", name="日期測試客戶")
    db.commit()

    r = _with_fake_llm(
        f"SELECT id, created_at FROM customers WHERE id = {customer.id}", "何時建立", client
    )

    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    created_at = body["rows"][0]["created_at"]
    assert isinstance(created_at, str)
    datetime.fromisoformat(created_at)  # 不炸即代表是合法 ISO 字串,不是 Python datetime repr


def test_nl_query_cte_wrapped_delete_blocked_and_orders_untouched(client, db):
    customer = customers.create_customer(db, type="individual", name="CTE 測試客戶")
    product = products.create_product(
        db, sku="NL-2", name="瓶J", list_price=Decimal("10.00"), current_stock=5
    )
    db.commit()
    created = client.post(
        "/orders",
        json={"customer_id": customer.id, "items": [{"product_id": product.id, "qty": 1}]},
    )
    assert created.status_code == 201

    r = _with_fake_llm(
        "WITH x AS (DELETE FROM orders RETURNING *) SELECT * FROM x", "砍光訂單", client
    )

    assert r.status_code == 200
    assert r.json()["status"] == "failed"
    assert len(order_repo.list_orders(db)) == 1
