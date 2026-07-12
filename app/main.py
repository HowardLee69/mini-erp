"""[edge] FastAPI app 組裝:啟動時建表、開 CORS(給 fe1 dashboard 預留)、掛載所有 router。"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.infra.db import rw_engine
from app.models import Base
from app.routers import admin, ai, customers, leads, orders, production, products, suppliers, webhooks

Base.metadata.create_all(rw_engine)

app = FastAPI(title="mini-erp")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

for _router_module in (
    customers, leads, products, orders, suppliers, production, webhooks, ai, admin
):
    app.include_router(_router_module.router)
