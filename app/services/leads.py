"""[biz] Lead → Customer 轉換(BUILD-SPEC §6):先查存在性分流 404/409,轉換本身走
原子條件更新,rowcount=0(已轉換過)→ 整交易 rollback,新建的 customer 不留痕跡。
"""
from sqlalchemy.orm import Session

from app.repositories import customers as customer_repo
from app.repositories import integration_logs as log_repo
from app.repositories import leads as lead_repo
from app.services.errors import LeadAlreadyConvertedError, LeadNotFoundError


def convert_lead(db: Session, lead_id: int):
    lead = lead_repo.get_lead(db, lead_id)
    if lead is None:
        raise LeadNotFoundError()

    try:
        # BUILD-SPEC 沒定義轉換出的 customer.type 該是什麼——leads 表本身沒有這個資訊,
        # 預設 individual(對方還只是一個聯絡人,不是已知的公司客戶)。
        customer = customer_repo.create_customer(db, type="individual", name=lead.name)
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
