"""[biz] Lead → Customer 轉換(BUILD-SPEC §6):先查存在性分流 404/409,轉換本身走
原子條件更新,rowcount=0(已轉換過)→ 整交易 rollback,新建的 customer 不留痕跡。
"""
from sqlalchemy.orm import Session

from app.repositories import customers as customer_repo
from app.repositories import integration_logs as log_repo
from app.repositories import leads as lead_repo
from app.services.errors import LeadAlreadyConvertedError, LeadNotFoundError


def convert_lead(db: Session, lead_id: int, customer_type: str = "individual"):
    lead = lead_repo.get_lead(db, lead_id)
    if lead is None:
        raise LeadNotFoundError()

    try:
        # F2:呼叫端可指名 company/individual(router 端 Pydantic Literal 已擋非法值);
        # 不指名時預設 individual——leads 表本身沒有能推導 company/individual 的欄位。
        customer = customer_repo.create_customer(db, type=customer_type, name=lead.name)
        if lead_repo.mark_converted(db, lead_id, customer.id) == 0:
            raise LeadAlreadyConvertedError()

        log_repo.create_log(
            db,
            source_type="lead",
            source_id=lead_id,
            action_type="lead.converted",
            target_type="customer",
            target_id=customer.id,
            status="success",
        )
        db.commit()
    except LeadAlreadyConvertedError:
        db.rollback()
        raise

    return customer
