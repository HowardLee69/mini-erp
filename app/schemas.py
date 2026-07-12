"""Pydantic request/response models(FastAPI 邊界用,BUILD-SPEC §6 回應形狀通則)。"""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class CustomerCreate(BaseModel):
    type: str
    name: str
    contact_info: str | None = None


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type: str
    name: str
    contact_info: str | None
    created_at: datetime


class LeadCreate(BaseModel):
    name: str
    source: str | None = None


class LeadOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    source: str | None
    status: str
    converted_customer_id: int | None
    created_at: datetime


class ProductCreate(BaseModel):
    sku: str
    name: str
    list_price: Decimal
    current_stock: int


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    sku: str
    name: str
    list_price: Decimal
    current_stock: int


class OrderItemCreate(BaseModel):
    product_id: int
    qty: int


class OrderCreate(BaseModel):
    customer_id: int
    items: list[OrderItemCreate]
    custom: bool = False


class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    customer_id: int
    status: str
    total_amount: Decimal
    custom: bool
    created_at: datetime
