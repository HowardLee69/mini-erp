"""[biz] R-5 outbox 執行(BUILD-SPEC §7.2)。create_batches_for_order 必須冪等:
同一 order_id 已存在 production_batches 就跳過,不會 retry 重跑就建出第二套。
"""
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.repositories import integration_logs as log_repo
from app.repositories import orders as order_repo
from app.repositories import production as production_repo


def create_batches_for_order(db: Session, order_id: int) -> None:
    if production_repo.exists_for_order(db, order_id):
        return
    for item in order_repo.get_order_items(db, order_id):
        production_repo.create_production_batch(
            db,
            order_id=order_id,
            product_id=item.product_id,
            quantity=item.qty,
            formula_version="TBD",
            batch_date=datetime.now(timezone.utc).date(),
            status="planned",
        )


def dispatch(db: Session, log_id: int, order_id: int) -> None:
    """post-commit 執行 outbox 型 log。下游失敗不回滾上游——呼叫這裡之前,上游(order)
    已經被呼叫端 commit 過了,這裡的 rollback 只會影響這個函式自己開的交易。
    """
    try:
        create_batches_for_order(db, order_id)
        db.commit()
        log_repo.mark_success(db, log_id)
        db.commit()
    except Exception as exc:
        db.rollback()
        log_repo.mark_failed(db, log_id, str(exc))
        db.commit()
