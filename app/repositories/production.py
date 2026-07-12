"""[data] production_batches + production_batch_materials 資料存取(BUILD-SPEC §4/§6/§7.2)。
exists_for_order 是 R-5 冪等 dispatch 的判斷依據——retry 重跑前先問「這訂單是不是已經建過生產批」。
"""
from datetime import date
from decimal import Decimal

from sqlalchemy import exists, select
from sqlalchemy.orm import Session

from app.models import ProductionBatch, ProductionBatchMaterial, SupplierBatch


def create_production_batch(
    db: Session,
    *,
    order_id: int | None,
    product_id: int,
    quantity: int,
    formula_version: str,
    batch_date: date,
    status: str = "planned",
) -> ProductionBatch:
    batch = ProductionBatch(
        order_id=order_id,
        product_id=product_id,
        quantity=quantity,
        formula_version=formula_version,
        status=status,
        batch_date=batch_date,
    )
    db.add(batch)
    db.flush()
    return batch


def create_batch_material(
    db: Session, *, production_batch_id: int, supplier_batch_id: int, quantity_used: Decimal
) -> ProductionBatchMaterial:
    material = ProductionBatchMaterial(
        production_batch_id=production_batch_id,
        supplier_batch_id=supplier_batch_id,
        quantity_used=quantity_used,
    )
    db.add(material)
    return material


def get_production_batch(db: Session, production_batch_id: int) -> ProductionBatch | None:
    return db.get(ProductionBatch, production_batch_id)


def list_production_batches(db: Session) -> list[ProductionBatch]:
    return list(db.scalars(select(ProductionBatch)))


def exists_for_order(db: Session, order_id: int) -> bool:
    return bool(db.scalar(select(exists().where(ProductionBatch.order_id == order_id))))


def supplier_batches_for_production_batch(
    db: Session, production_batch_id: int
) -> list[SupplierBatch]:
    return list(
        db.scalars(
            select(SupplierBatch)
            .join(
                ProductionBatchMaterial,
                ProductionBatchMaterial.supplier_batch_id == SupplierBatch.id,
            )
            .where(ProductionBatchMaterial.production_batch_id == production_batch_id)
        )
    )
