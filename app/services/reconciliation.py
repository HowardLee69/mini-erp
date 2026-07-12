"""[biz] 對帳(R-4,BUILD-SPEC §7.3):比對 Σpayments vs order.total_amount,分類 diff_status。
每輪先清空 reconciliation_records 再重寫——對帳結果是可重算的衍生資訊,不用增量維護。
"""
from collections import defaultdict
from decimal import Decimal

from sqlalchemy.orm import Session

from app.repositories import orders as order_repo
from app.repositories import payments as payment_repo
from app.repositories import reconciliation as reconciliation_repo


def run_reconciliation(db: Session) -> None:
    reconciliation_repo.clear_all(db)

    paid_by_order: dict[int, Decimal] = defaultdict(lambda: Decimal("0"))
    for payment in payment_repo.list_payments(db):
        if payment.order_id is None:
            reconciliation_repo.create_record(
                db,
                payment_id=payment.id,
                order_id=None,
                expected_amount=None,
                actual_amount=payment.amount,
                diff_status="orphan_payment",
            )
        else:
            paid_by_order[payment.order_id] += payment.amount

    for order in order_repo.list_orders(db):
        actual = paid_by_order.get(order.id, Decimal("0"))
        if actual == 0 and order.status == "pending":
            diff_status = "unpaid_order"
        elif actual == order.total_amount:
            diff_status = "matched"
        elif actual < order.total_amount:
            diff_status = "underpaid"
        else:
            diff_status = "overpaid"

        reconciliation_repo.create_record(
            db,
            payment_id=None,
            order_id=order.id,
            expected_amount=order.total_amount,
            actual_amount=actual,
            diff_status=diff_status,
        )

    db.commit()
