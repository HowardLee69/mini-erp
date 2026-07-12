"""[edge] /reconciliation-records(查詢)+ /integration-logs(查詢 + retry)。"""
from fastapi import APIRouter, HTTPException

from app.infra.db import Db
from app.repositories import integration_logs as log_repo
from app.repositories import reconciliation as reconciliation_repo
from app.schemas import IntegrationLogOut, ReconciliationRecordOut
from app.services import production as production_service

router = APIRouter(tags=["admin"])


@router.get("/reconciliation-records", response_model=list[ReconciliationRecordOut])
def list_reconciliation_records(db: Db, diff_status: str | None = None):
    return reconciliation_repo.list_records(db, diff_status=diff_status)


@router.get("/integration-logs", response_model=list[IntegrationLogOut])
def list_integration_logs(db: Db, status: str | None = None):
    return log_repo.list_logs(db, status=status)


@router.post("/integration-logs/{log_id}/retry", response_model=IntegrationLogOut)
def retry_integration_log(log_id: int, db: Db):
    log = log_repo.get_log(db, log_id)
    if log is None:
        raise HTTPException(404, "integration log not found")
    if log.status == "success":
        raise HTTPException(409, "log_not_retryable")

    log_repo.increment_retry_count(db, log_id)
    db.commit()

    # dispatch 表(BUILD-SPEC §7.2)目前只有一種 outbox 動作;多型別時才值得真正做成查表。
    if log.action_type == "production_batch.create":
        production_service.dispatch(db, log.id, log.source_id)

    db.refresh(log)
    return log
