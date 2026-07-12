"""[data] leads 資料存取(BUILD-SPEC §4/§6)。mark_converted 是給 §7 lead-convert
流程用的原子條件更新——回傳 rowcount,rowcount=0 代表該 lead 已是 converted(呼叫端據此判斷 409)。
"""
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Lead


def create_lead(db: Session, *, name: str, source: str | None, status: str = "new") -> Lead:
    lead = Lead(name=name, source=source, status=status)
    db.add(lead)
    db.flush()
    return lead


def get_lead(db: Session, lead_id: int) -> Lead | None:
    return db.get(Lead, lead_id)


def list_leads(db: Session) -> list[Lead]:
    return list(db.scalars(select(Lead)))


def mark_converted(db: Session, lead_id: int, customer_id: int) -> int:
    result = db.execute(
        update(Lead)
        .where(Lead.id == lead_id, Lead.status != "converted")
        .values(status="converted", converted_customer_id=customer_id)
    )
    return result.rowcount
