"""[data] payments 資料存取(BUILD-SPEC §4/§6)。insert_if_new 是 webhook 冪等寫入的核心:
用 Postgres ON CONFLICT DO NOTHING + RETURNING 判斷這筆 gateway_txn_id 是不是第一次見到,
不是「先 SELECT 再 INSERT」兩步——兩個同時進來的重複 webhook 用兩步寫法都會以為自己是第一筆。
"""
from datetime import datetime
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.orm import Session

from app.models import Payment


def insert_if_new(
    db: Session,
    *,
    gateway_txn_id: str,
    order_id: int | None,
    amount: Decimal,
    method: str,
    paid_at: datetime,
) -> int | None:
    stmt = (
        pg_insert(Payment)
        .values(
            gateway_txn_id=gateway_txn_id,
            order_id=order_id,
            amount=amount,
            method=method,
            paid_at=paid_at,
        )
        .on_conflict_do_nothing(index_elements=["gateway_txn_id"])
        .returning(Payment.id)
    )
    row = db.execute(stmt).first()
    return row[0] if row else None


def get_payment(db: Session, payment_id: int) -> Payment | None:
    return db.get(Payment, payment_id)


def list_payments(db: Session) -> list[Payment]:
    return list(db.scalars(select(Payment)))
