"""[data] orders + order_items 資料存取(BUILD-SPEC §4/§6)。純 DB 操作——防超賣的
原子扣庫存在 repositories/products.py(deduct_stock),這裡只負責寫入 order 本身與明細列。
"""
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Order, OrderItem


def create_order(
    db: Session,
    *,
    customer_id: int,
    total_amount: Decimal,
    custom: bool = False,
    status: str = "pending",
) -> Order:
    order = Order(customer_id=customer_id, status=status, total_amount=total_amount, custom=custom)
    db.add(order)
    db.flush()
    return order


def create_order_item(
    db: Session, *, order_id: int, product_id: int, qty: int, unit_price: Decimal
) -> OrderItem:
    item = OrderItem(order_id=order_id, product_id=product_id, qty=qty, unit_price=unit_price)
    db.add(item)
    return item


def get_order(db: Session, order_id: int) -> Order | None:
    return db.get(Order, order_id)


def list_orders(db: Session) -> list[Order]:
    return list(db.scalars(select(Order)))


def get_order_items(db: Session, order_id: int) -> list[OrderItem]:
    return list(db.scalars(select(OrderItem).where(OrderItem.order_id == order_id)))


def set_status(db: Session, order_id: int, status: str) -> None:
    order = db.get(Order, order_id)
    order.status = status
