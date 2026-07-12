"""[edge] /production-batches——CRUD + R-3 溯源查詢的另一半。POST 只建「備貨」批次
(order_id 恆為 None);訂單客製批次只能透過 R-5 自動 dispatch 產生,不開放直接指定 order_id
——避免 API 呼叫端繞過 exists_for_order 那個冪等防線,建出跟訂單對不上的批次。F5:body 帶
order_id 一律 422 拒收(寧可大聲失敗,不要安靜忽略呼叫端的欄位)。
"""
from fastapi import APIRouter, HTTPException

from app.infra.db import Db
from app.repositories import production as production_repo
from app.schemas import ProductionBatchCreate, ProductionBatchOut, SupplierBatchOut

router = APIRouter(prefix="/production-batches", tags=["production"])


@router.post("", response_model=ProductionBatchOut, status_code=201)
def create_production_batch(body: ProductionBatchCreate, db: Db):
    if body.order_id is not None:
        raise HTTPException(422, "custom_batches_created_via_order_flow")
    batch = production_repo.create_production_batch(
        db,
        order_id=None,
        product_id=body.product_id,
        quantity=body.quantity,
        formula_version=body.formula_version,
        batch_date=body.batch_date,
    )
    db.commit()
    db.refresh(batch)
    return batch


@router.get("", response_model=list[ProductionBatchOut])
def list_production_batches(db: Db):
    return production_repo.list_production_batches(db)


@router.get("/{production_batch_id}", response_model=ProductionBatchOut)
def get_production_batch(production_batch_id: int, db: Db):
    batch = production_repo.get_production_batch(db, production_batch_id)
    if batch is None:
        raise HTTPException(404, "production batch not found")
    return batch


@router.get("/{production_batch_id}/supplier-batches", response_model=list[SupplierBatchOut])
def production_batch_traceability(production_batch_id: int, db: Db):
    batch = production_repo.get_production_batch(db, production_batch_id)
    if batch is None:
        raise HTTPException(404, "production batch not found")
    return production_repo.supplier_batches_for_production_batch(db, production_batch_id)
