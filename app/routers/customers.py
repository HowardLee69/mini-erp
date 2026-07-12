"""[edge] /customers——純 CRUD、無業務規則,直接呼叫 repositories,不繞經 services。"""
from fastapi import APIRouter, HTTPException

from app.infra.db import Db
from app.repositories import customers as customer_repo
from app.schemas import CustomerCreate, CustomerOut

router = APIRouter(prefix="/customers", tags=["customers"])


@router.post("", response_model=CustomerOut, status_code=201)
def create_customer(body: CustomerCreate, db: Db):
    customer = customer_repo.create_customer(
        db, type=body.type, name=body.name, contact_info=body.contact_info
    )
    db.commit()
    db.refresh(customer)
    return customer


@router.get("", response_model=list[CustomerOut])
def list_customers(db: Db):
    return customer_repo.list_customers(db)


@router.get("/{customer_id}", response_model=CustomerOut)
def get_customer(customer_id: int, db: Db):
    customer = customer_repo.get_customer(db, customer_id)
    if customer is None:
        raise HTTPException(404, "customer not found")
    return customer
