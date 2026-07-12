"""[data] products 資料存取(BUILD-SPEC §4/§6)。deduct_stock 是 R-2 防超賣的原子扣庫存——
回傳 rowcount,rowcount=0 代表庫存不足(呼叫端據此 rollback + 409 insufficient_stock)。
"""
from decimal import Decimal

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Product


def create_product(
    db: Session, *, sku: str, name: str, list_price: Decimal, current_stock: int
) -> Product:
    product = Product(sku=sku, name=name, list_price=list_price, current_stock=current_stock)
    db.add(product)
    db.flush()
    return product


def get_product(db: Session, product_id: int) -> Product | None:
    return db.get(Product, product_id)


def get_products_by_ids(db: Session, product_ids: list[int]) -> list[Product]:
    """F1 批次存在性查驗:一次查出 items 內所有 product_id 對應的列(含 list_price,
    價格快照沿用同一批結果,不再逐項重查)。回傳的列數 < 傳入 id 數即代表有缺。
    """
    return list(db.scalars(select(Product).where(Product.id.in_(product_ids))))


def list_products(db: Session) -> list[Product]:
    return list(db.scalars(select(Product)))


def deduct_stock(db: Session, product_id: int, qty: int) -> int:
    result = db.execute(
        update(Product)
        .where(Product.id == product_id, Product.current_stock >= qty)
        .values(current_stock=Product.current_stock - qty)
    )
    return result.rowcount
