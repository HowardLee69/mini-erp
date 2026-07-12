"""[edge] /webhooks/payment——金流通知,轉呼叫 services 的冪等處理。"""
from fastapi import APIRouter

from app.infra.db import Db
from app.schemas import PaymentWebhookIn
from app.services import payments as payment_service

router = APIRouter(prefix="/webhooks", tags=["webhooks"])


@router.post("/payment")
def payment_webhook(body: PaymentWebhookIn, db: Db):
    return payment_service.handle_payment_webhook(
        db,
        gateway_txn_id=body.gateway_txn_id,
        order_id=body.order_id,
        amount=body.amount,
        method=body.method,
        paid_at=body.paid_at,
    )
