"""Pydantic request/response models(FastAPI 邊界用,BUILD-SPEC §6 回應形狀通則)。"""
from datetime import date, datetime
from decimal import Decimal
from typing import Literal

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


class LeadConvertIn(BaseModel):
    type: Literal["company", "individual"] = "individual"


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


class SupplierCreate(BaseModel):
    name: str
    contact_info: str | None = None


class SupplierOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    contact_info: str | None


class SupplierBatchCreate(BaseModel):
    supplier_id: int
    material_name: str
    batch_no: str
    received_date: date


class SupplierBatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    supplier_id: int
    material_name: str
    batch_no: str
    received_date: date


class ProductionBatchCreate(BaseModel):
    product_id: int
    quantity: int
    formula_version: str
    batch_date: date
    order_id: int | None = None


class ProductionBatchOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int | None
    product_id: int
    quantity: int
    formula_version: str
    status: str
    batch_date: date


class PaymentWebhookIn(BaseModel):
    gateway_txn_id: str
    order_id: int | None = None
    amount: Decimal
    method: str
    paid_at: datetime


class NLQueryIn(BaseModel):
    question: str


class NLQueryOut(BaseModel):
    status: str
    answer: str | None
    sql: str
    rows: list[dict] | None
    reason: str | None


class ReconciliationRecordOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    payment_id: int | None
    order_id: int | None
    expected_amount: Decimal | None
    actual_amount: Decimal | None
    diff_status: str
    checked_at: datetime


class IntegrationLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source_type: str
    source_id: int
    action_type: str
    target_type: str | None
    target_id: int | None
    status: str
    retry_count: int
    error: str | None
    created_at: datetime
    last_attempted_at: datetime | None
