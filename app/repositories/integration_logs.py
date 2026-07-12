"""[data] integration_logs 資料存取(BUILD-SPEC §4/§6/§7.2)。只給原子的狀態轉移函式
(mark_success/mark_failed/increment_retry_count)——什麼時候該 retry、該不該擋
(409 log_not_retryable)是 services 層的判斷,這裡不做決定。
"""
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import IntegrationLog


def create_log(
    db: Session,
    *,
    source_type: str,
    source_id: int,
    action_type: str,
    status: str,
    target_type: str | None = None,
    target_id: int | None = None,
) -> IntegrationLog:
    log = IntegrationLog(
        source_type=source_type,
        source_id=source_id,
        action_type=action_type,
        target_type=target_type,
        target_id=target_id,
        status=status,
    )
    db.add(log)
    db.flush()
    return log


def get_log(db: Session, log_id: int) -> IntegrationLog | None:
    return db.get(IntegrationLog, log_id)


def list_logs(db: Session, status: str | None = None) -> list[IntegrationLog]:
    stmt = select(IntegrationLog)
    if status is not None:
        stmt = stmt.where(IntegrationLog.status == status)
    return list(db.scalars(stmt))


def mark_success(db: Session, log_id: int, *, target_id: int | None = None) -> None:
    log = db.get(IntegrationLog, log_id)
    log.status = "success"
    log.error = None
    log.last_attempted_at = datetime.now(timezone.utc)
    if target_id is not None:
        log.target_id = target_id


def mark_failed(db: Session, log_id: int, error: str) -> None:
    log = db.get(IntegrationLog, log_id)
    log.status = "failed"
    log.error = error
    log.last_attempted_at = datetime.now(timezone.utc)


def increment_retry_count(db: Session, log_id: int) -> None:
    log = db.get(IntegrationLog, log_id)
    log.retry_count += 1
