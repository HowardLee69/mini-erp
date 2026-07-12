"""[biz] 下單:R-2 防超賣 + R-5 outbox 觸發(BUILD-SPEC §6/§7.1/§7.2)。"""
from decimal import Decimal
from typing import Protocol

from sqlalchemy.orm import Session

from app.repositories import integration_logs as log_repo
from app.repositories import orders as order_repo
from app.repositories import products as product_repo
from app.services import production as production_service
from app.services.errors import DuplicateProductError, InsufficientStockError


class OrderItemLike(Protocol):
    product_id: int
    qty: int


def place_order(
    db: Session, *, customer_id: int, items: list[OrderItemLike], custom: bool = False
):
    product_ids = [item.product_id for item in items]
    if len(product_ids) != len(set(product_ids)):
        raise DuplicateProductError()

    # 先算好每一品項的快照單價(讀取,不寫入)——product 不存在時視同庫存不足,
    # 收斂到同一個 409 路徑(BUILD-SPEC §6 沒有另外列 404,不無故新增一條錯誤路徑)。
    priced_items = []
    for item in items:
        product = product_repo.get_product(db, item.product_id)
        if product is None:
            raise InsufficientStockError()
        priced_items.append((item.product_id, item.qty, product.list_price))

    total_amount = sum((qty * price for _, qty, price in priced_items), Decimal("0"))

    log = None
    try:
        order = order_repo.create_order(
            db, customer_id=customer_id, total_amount=total_amount, custom=custom
        )
        for product_id, qty, unit_price in priced_items:
            order_repo.create_order_item(
                db, order_id=order.id, product_id=product_id, qty=qty, unit_price=unit_price
            )
            if product_repo.deduct_stock(db, product_id, qty) == 0:
                raise InsufficientStockError()

        if custom:
            log = log_repo.create_log(
                db,
                source_type="order",
                source_id=order.id,
                action_type="production_batch.create",
                target_type="production_batch",
                status="pending",
            )
        db.commit()
    except InsufficientStockError:
        db.rollback()
        raise

    if log is not None:
        production_service.dispatch(db, log.id, order.id)

    return order
