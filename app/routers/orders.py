"""[edge] /orders——GET 是純 CRUD;POST 有業務規則(防超賣、outbox 觸發),走 services。"""
from fastapi import APIRouter, HTTPException

from app.infra.db import Db
from app.repositories import orders as order_repo
from app.schemas import OrderCreate, OrderOut
from app.services import orders as order_service
from app.services.errors import (
    DuplicateProductError,
    InsufficientStockError,
    ProductNotFoundError,
)

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderOut, status_code=201)
def create_order(body: OrderCreate, db: Db):
    try:
        order = order_service.place_order(
            db, customer_id=body.customer_id, items=body.items, custom=body.custom
        )
    except DuplicateProductError:
        raise HTTPException(422, "duplicate product_id in items")
    except ProductNotFoundError as exc:
        missing = ",".join(str(product_id) for product_id in exc.missing_ids)
        raise HTTPException(422, f"product_not_found: {missing}")
    except InsufficientStockError:
        raise HTTPException(409, "insufficient_stock")
    return order


@router.get("", response_model=list[OrderOut])
def list_orders(db: Db):
    return order_repo.list_orders(db)


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: Db):
    order = order_repo.get_order(db, order_id)
    if order is None:
        raise HTTPException(404, "order not found")
    return order
