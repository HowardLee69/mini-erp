"""[biz] 金流 webhook(BUILD-SPEC §6/§7):冪等寫入 + 訂單標記已付款(留痕型)。
order_id 為 None(孤兒入帳)時只記付款,不動訂單、不寫留痕(沒有 target 可指)。
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import integration_logs as log_repo
from app.repositories import orders as order_repo
from app.repositories import payments as payment_repo


def handle_payment_webhook(
    db: Session,
    *,
    gateway_txn_id: str,
    order_id: int | None,
    amount: Decimal,
    method: str,
    paid_at: datetime,
) -> dict:
    payment_id = payment_repo.insert_if_new(
        db,
        gateway_txn_id=gateway_txn_id,
        order_id=order_id,
        amount=amount,
        method=method,
        paid_at=paid_at,
    )
    if payment_id is None:
        db.commit()
        return {"status": "duplicate"}

    if order_id is not None:
        order_repo.set_status(db, order_id, "paid")
        log_repo.create_log(
            db,
            source_type="payment",
            source_id=payment_id,
            action_type="order.marked_paid",
            target_type="order",
            target_id=order_id,
            status="success",
        )

    db.commit()
    return {"status": "ok"}
