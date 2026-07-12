"""[edge] /suppliers + /supplier-batches——純 CRUD + R-3 溯源查詢的一半。"""
from fastapi import APIRouter, HTTPException

from app.infra.db import Db
from app.repositories import suppliers as supplier_repo
from app.schemas import (
    ProductionBatchOut,
    SupplierBatchCreate,
    SupplierBatchOut,
    SupplierCreate,
    SupplierOut,
)

router = APIRouter(tags=["suppliers"])


@router.post("/suppliers", response_model=SupplierOut, status_code=201)
def create_supplier(body: SupplierCreate, db: Db):
    supplier = supplier_repo.create_supplier(db, name=body.name, contact_info=body.contact_info)
    db.commit()
    db.refresh(supplier)
    return supplier


@router.get("/suppliers", response_model=list[SupplierOut])
def list_suppliers(db: Db):
    return supplier_repo.list_suppliers(db)


@router.post("/supplier-batches", response_model=SupplierBatchOut, status_code=201)
def create_supplier_batch(body: SupplierBatchCreate, db: Db):
    batch = supplier_repo.create_supplier_batch(
        db,
        supplier_id=body.supplier_id,
        material_name=body.material_name,
        batch_no=body.batch_no,
        received_date=body.received_date,
    )
    db.commit()
    db.refresh(batch)
    return batch


@router.get("/supplier-batches", response_model=list[SupplierBatchOut])
def list_supplier_batches(db: Db):
    return supplier_repo.list_supplier_batches(db)


@router.get(
    "/supplier-batches/{supplier_batch_id}/production-batches",
    response_model=list[ProductionBatchOut],
)
def supplier_batch_traceability(supplier_batch_id: int, db: Db):
    batch = supplier_repo.get_supplier_batch(db, supplier_batch_id)
    if batch is None:
        raise HTTPException(404, "supplier batch not found")
    return supplier_repo.production_batches_for_supplier_batch(db, supplier_batch_id)
