"""[cli] 對帳 job(BUILD-SPEC §7.3):python -m app.jobs.reconcile。
排程怎麼掛(cron / systemd timer)不在本次 scope 內——手動跑或排程跑,呼叫的是同一支。
"""
from app.infra.db import SessionLocal
from app.services import reconciliation as reconciliation_service


def main() -> None:
    db = SessionLocal()
    try:
        reconciliation_service.run_reconciliation(db)
    finally:
        db.close()
    print("reconciliation done")


if __name__ == "__main__":
    main()
