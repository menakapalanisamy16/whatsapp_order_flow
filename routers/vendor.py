from fastapi import APIRouter, Form
from database import SessionLocal
from models import Vendor
from typing import Optional, List

router = APIRouter(prefix="/vendor", tags=["Vendor"])


@router.post("/create")
async def create_vendor(
    caller_crm_vendor_id: str = Form(...),
    sender_phone: str = Form(...),
    auth_sid: str = Form(...),
    auth_token: str = Form(...)
):
    with SessionLocal() as db:
        if db.query(Vendor).filter_by(caller_crm_vendor_id=caller_crm_vendor_id).first():
            return {"status": "error", "message": "Vendor already exists"}

        vendor = Vendor(
            caller_crm_vendor_id=caller_crm_vendor_id,
            sender_phone=sender_phone,
            auth_sid=auth_sid,
            auth_token=auth_token
        )
        db.add(vendor)
        db.commit()

    return {"status": "success"}


@router.get("/by-crm-id")
async def get_vendor_by_crm_id(caller_crm_vendor_id: str):
    with SessionLocal() as db:
        vendor = db.query(Vendor)\
                   .filter(
                       Vendor.caller_crm_vendor_id == caller_crm_vendor_id,
                       Vendor.status == 1
                   ).first()

        if not vendor:
            return {"status": "error", "message": "Vendor not found"}

        return {
            "id": vendor.id,
            "caller_crm_vendor_id": vendor.caller_crm_vendor_id,
            "sender_phone": vendor.sender_phone,
            "status": vendor.status,
            "created_at": vendor.created_at
        }

@router.get("/all")
async def get_all_vendors():
    with SessionLocal() as db:
        vendors = db.query(Vendor).all()

        return [
            {
                "id": v.id,
                "caller_crm_vendor_id": v.caller_crm_vendor_id,
                "sender_phone": v.sender_phone,
                "status": v.status,
                "created_at": v.created_at
            }
            for v in vendors
        ]


@router.get("/by-sender-phone")
async def get_vendor_by_sender_phone(sender_phone: str):
    with SessionLocal() as db:
        vendor = db.query(Vendor)\
                   .filter(Vendor.sender_phone == sender_phone)\
                   .first()

        if not vendor:
            return {"status": "error", "message": "Vendor not found"}

        return {
            "id": vendor.id,
            "caller_crm_vendor_id": vendor.caller_crm_vendor_id,
            "sender_phone": vendor.sender_phone,
            "status": vendor.status,
            "created_at": vendor.created_at
        }



@router.put("/update")
async def update_vendor(
    caller_crm_vendor_id: str = Form(...),
    sender_phone: Optional[str] = Form(None),
    auth_sid: Optional[str] = Form(None),
    auth_token: Optional[str] = Form(None),
    status: Optional[int] = Form(None)
):
    with SessionLocal() as db:
        vendor = db.query(Vendor)\
                   .filter(Vendor.caller_crm_vendor_id == caller_crm_vendor_id)\
                   .first()

        if not vendor:
            return {"status": "error", "message": "Vendor not found"}

        if sender_phone is not None:
            vendor.sender_phone = sender_phone
        if auth_sid is not None:
            vendor.auth_sid = auth_sid
        if auth_token is not None:
            vendor.auth_token = auth_token
        if status is not None:
            vendor.status = status

        db.commit()

        return {"status": "success", "message": "Vendor updated"}
