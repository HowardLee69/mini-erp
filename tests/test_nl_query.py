"""BUILD-SPEC §9 測試 11:/nl-query 用假 LLM——合法 SELECT 序列化正確;DELETE/多語句被擋。"""
from decimal import Decimal

from app.infra.llm import get_llm_client
from app.main import app
from app.repositories import customers, products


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
