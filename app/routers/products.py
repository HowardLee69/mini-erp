"""[edge] /products——純 CRUD、無業務規則(§6 只列 POST/GET,沒有 GET /{id})。"""
from fastapi import APIRouter

from app.infra.db import Db
from app.repositories import products as product_repo
from app.schemas import ProductCreate, ProductOut

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=ProductOut, status_code=201)
def create_product(body: ProductCreate, db: Db):
    product = product_repo.create_product(
        db,
        sku=body.sku,
        name=body.name,
        list_price=body.list_price,
        current_stock=body.current_stock,
    )
    db.commit()
    db.refresh(product)
    return product


@router.get("", response_model=list[ProductOut])
def list_products(db: Db):
    return product_repo.list_products(db)
