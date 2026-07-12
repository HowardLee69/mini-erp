"""[data] reconciliation_records 資料存取(BUILD-SPEC §4/§6/§7.3)。
clear_all 對應對帳 job「每輪先清空再寫」的取捨(衍生資訊可重算,README 記)。
"""
from decimal import Decimal

from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.models import ReconciliationRecord


def create_record(
    db: Session,
    *,
    payment_id: int | None,
    order_id: int | None,
    expected_amount: Decimal | None,
    actual_amount: Decimal | None,
    diff_status: str,
) -> ReconciliationRecord:
    record = ReconciliationRecord(
        payment_id=payment_id,
        order_id=order_id,
        expected_amount=expected_amount,
        actual_amount=actual_amount,
        diff_status=diff_status,
    )
    db.add(record)
    return record


def list_records(db: Session, diff_status: str | None = None) -> list[ReconciliationRecord]:
    stmt = select(ReconciliationRecord)
    if diff_status is not None:
        stmt = stmt.where(ReconciliationRecord.diff_status == diff_status)
    return list(db.scalars(stmt))


def clear_all(db: Session) -> None:
    db.execute(delete(ReconciliationRecord))
