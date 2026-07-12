"""[data] customers 資料存取(BUILD-SPEC §4/§6)。不含業務規則,純 DB 操作。"""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Customer


def create_customer(
    db: Session, *, type: str, name: str, contact_info: str | None = None
) -> Customer:
    customer = Customer(type=type, name=name, contact_info=contact_info)
    db.add(customer)
    db.flush()
    return customer


def get_customer(db: Session, customer_id: int) -> Customer | None:
    return db.get(Customer, customer_id)


def list_customers(db: Session) -> list[Customer]:
    return list(db.scalars(select(Customer)))
