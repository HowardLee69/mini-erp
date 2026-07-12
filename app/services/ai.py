"""[biz] R-6 自然語言查詢(BUILD-SPEC §5/§6/§7.4)。硬防線是 mini_erp_ro 角色本身的
DB 權限(即使軟防線在這裡漏掉什麼,資料庫層還是會擋);軟防線只做額外的早期攔截。
"""
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import Engine, text

from app.infra.llm import LLMClient

SCHEMA_DOC = """
customers(id, type, name, contact_info, created_at)
contacts(id, customer_id->customers, name, role, email, phone)
leads(id, name, source, status, converted_customer_id->customers, created_at)
products(id, sku, name, list_price, current_stock)
orders(id, customer_id->customers, status, total_amount, custom, created_at)
order_items(order_id->orders, product_id->products, qty, unit_price)
payments(id, order_id->orders, gateway_txn_id, amount, method, paid_at, received_at)
reconciliation_records(id, payment_id->payments, order_id->orders, expected_amount, actual_amount, diff_status, checked_at)
suppliers(id, name, contact_info)
supplier_batches(id, supplier_id->suppliers, material_name, batch_no, received_date)
production_batches(id, order_id->orders, product_id->products, quantity, formula_version, status, batch_date)
production_batch_materials(production_batch_id->production_batches, supplier_batch_id->supplier_batches, quantity_used)
integration_logs(id, source_type, source_id, action_type, target_type, target_id, status, retry_count, error, created_at, last_attempted_at)
""".strip()

ROW_LIMIT = 50


def _is_safe_query(sql: str) -> tuple[bool, str | None]:
    body = sql.strip().rstrip(";").strip()
    if not body:
        return False, "empty query"
    if ";" in body:
        return False, "multiple statements not allowed"
    first_word = body.split(None, 1)[0].lower()
    if first_word not in ("select", "with"):
        return False, "only SELECT/WITH queries allowed"
    return True, None


def _serialize_value(value):
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    return value


def _execute_readonly(ro_engine: Engine, sql: str) -> list[dict]:
    with ro_engine.begin() as conn:
        conn.execute(text("SET LOCAL statement_timeout = '3s'"))
        result = conn.execute(text(sql))
        columns = result.keys()
        rows = result.fetchmany(ROW_LIMIT)
    return [{col: _serialize_value(val) for col, val in zip(columns, row)} for row in rows]


def _derive_answer(rows: list[dict]) -> str | None:
    # LLMClient 介面只有 generate_sql,沒有「把結果講成一句話」的方法(不加第二次 LLM 呼叫)——
    # 這裡只處理最常見的單一數值查詢(如「有幾個」),其餘情況把 answer 留給 rows 自己說話。
    if len(rows) == 1 and len(rows[0]) == 1:
        return str(next(iter(rows[0].values())))
    return None


def answer_question(llm_client: LLMClient, ro_engine: Engine, question: str) -> dict:
    sql = llm_client.generate_sql(question, SCHEMA_DOC)

    safe, reason = _is_safe_query(sql)
    if not safe:
        return {"status": "failed", "answer": None, "sql": sql, "rows": None, "reason": reason}

    try:
        rows = _execute_readonly(ro_engine, sql)
    except Exception as exc:
        return {"status": "failed", "answer": None, "sql": sql, "rows": None, "reason": str(exc)}

    return {
        "status": "ok",
        "answer": _derive_answer(rows),
        "sql": sql,
        "rows": rows,
        "reason": None,
    }
