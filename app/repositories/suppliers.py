"""[data] suppliers + supplier_batches 資料存取(BUILD-SPEC §4/§6)。
production_batches_for_supplier_batch 是 R-3 召回查詢的一半(這批原料進了哪些生產批);
另一半(生產批用了哪些原料批)對稱地放在 repositories/production.py。
"""
from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ProductionBatch, ProductionBatchMaterial, Supplier, SupplierBatch


def create_supplier(db: Session, *, name: str, contact_info: str | None = None) -> Supplier:
    supplier = Supplier(name=name, contact_info=contact_info)
    db.add(supplier)
    db.flush()
    return supplier


def get_supplier(db: Session, supplier_id: int) -> Supplier | None:
    return db.get(Supplier, supplier_id)


def list_suppliers(db: Session) -> list[Supplier]:
    return list(db.scalars(select(Supplier)))


def create_supplier_batch(
    db: Session, *, supplier_id: int, material_name: str, batch_no: str, received_date: date
) -> SupplierBatch:
    batch = SupplierBatch(
        supplier_id=supplier_id,
        material_name=material_name,
        batch_no=batch_no,
        received_date=received_date,
    )
    db.add(batch)
    db.flush()
    return batch


def get_supplier_batch(db: Session, supplier_batch_id: int) -> SupplierBatch | None:
    return db.get(SupplierBatch, supplier_batch_id)


def list_supplier_batches(db: Session) -> list[SupplierBatch]:
    return list(db.scalars(select(SupplierBatch)))


def production_batches_for_supplier_batch(
    db: Session, supplier_batch_id: int
) -> list[ProductionBatch]:
    return list(
        db.scalars(
            select(ProductionBatch)
            .join(
                ProductionBatchMaterial,
                ProductionBatchMaterial.production_batch_id == ProductionBatch.id,
            )
            .where(ProductionBatchMaterial.supplier_batch_id == supplier_batch_id)
        )
    )
