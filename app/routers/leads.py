"""[edge] /leads——建立/查詢是純 CRUD;convert 有業務規則(404/409 分流),走 services。"""
from fastapi import APIRouter, HTTPException

from app.infra.db import Db
from app.repositories import leads as lead_repo
from app.schemas import CustomerOut, LeadConvertIn, LeadCreate, LeadOut
from app.services import leads as lead_service
from app.services.errors import LeadAlreadyConvertedError, LeadNotFoundError

router = APIRouter(prefix="/leads", tags=["leads"])


@router.post("", response_model=LeadOut, status_code=201)
def create_lead(body: LeadCreate, db: Db):
    lead = lead_repo.create_lead(db, name=body.name, source=body.source)
    db.commit()
    db.refresh(lead)
    return lead


@router.get("", response_model=list[LeadOut])
def list_leads(db: Db):
    return lead_repo.list_leads(db)


@router.post("/{lead_id}/convert", response_model=CustomerOut, status_code=201)
def convert_lead(lead_id: int, db: Db, body: LeadConvertIn = LeadConvertIn()):
    try:
        customer = lead_service.convert_lead(db, lead_id, customer_type=body.type)
    except LeadNotFoundError:
        raise HTTPException(404, "lead not found")
    except LeadAlreadyConvertedError:
        raise HTTPException(409, "lead_already_converted")
    return customer
