from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import List

from database import SessionLocal
from models import ChatHistory
from utils.helpers import logger, normalize_whatsapp_number

from websocket import manager
from sqlalchemy import case, func, or_



router = APIRouter(prefix="/chat", tags=["Chat"])


# =========================
# Pydantic Schemas
# =========================
class SeenByUpdateRequest(BaseModel):
    message_id: int
    agent_id: str


# =========================
# Update Seen Status
# =========================
@router.post("/update-seen")
async def update_seen(request: SeenByUpdateRequest):
    try:
        with SessionLocal() as db:
            msg = (
                db.query(ChatHistory)
                .filter(ChatHistory.id == request.message_id)
                .first()
            )

            if not msg:
                return {"status": "error", "message": "Message not found"}

            current_seen = list(msg.seen_by) if msg.seen_by else []

            if request.agent_id not in current_seen:
                current_seen.append(request.agent_id)
                msg.seen_by = current_seen
                db.commit()

            return {
                "status": "success",
                "message_id": msg.id,
                "seen_by": msg.seen_by
            }

    except Exception as e:
        logger.error(f"Update seen error: {e}", exc_info=True)
        return {"status": "error", "message": str(e)}


# =========================
# Get Messages By Vendor (Pagination)
# =========================
@router.get("/messages/by-vendor")
async def get_messages_by_vendor(vendor_id: str, page: int = 1, limit: int = 20):

    offset = (page - 1) * limit

    with SessionLocal() as db:

        total = db.query(ChatHistory)\
            .filter(ChatHistory.vendor_id == vendor_id)\
            .count()

        messages = db.query(ChatHistory)\
            .filter(ChatHistory.vendor_id == vendor_id)\
            .order_by(ChatHistory.created_at.desc(), ChatHistory.id.desc())\
            .offset(offset)\
            .limit(limit)\
            .all()

        return {
            "vendor_id": vendor_id,
            "page": page,
            "limit": limit,
            "total": total,
            "total_pages": (total + limit - 1) // limit,

            "data": [
                {
                    "id": m.id,
                    "direction": m.direction,
                    "sender": m.sender,
                    "receiver": m.receiver,
                    "message_body": m.message_body,
                    "media_urls": m.media_urls,
                    "agent_id": m.agent_id,
                    "seen_by": m.seen_by,

                    # ✅ LOCATION ADDED
                    "latitude": m.latitude,
                    "longitude": m.longitude,

                    "created_at": m.created_at
                }
                for m in messages
            ]
        }



@router.websocket("/ws/chat/{vendor_id}")
async def chat_websocket(websocket: WebSocket, vendor_id: str):
    await manager.connect(vendor_id, websocket)

    try:
        # ðŸ”¹ 1. Fetch chat history (recent first)
        with SessionLocal() as db:
            messages = (
                db.query(ChatHistory)
                .filter(ChatHistory.vendor_id == vendor_id)
                .order_by(
                    ChatHistory.created_at.desc(),
                    ChatHistory.id.desc()
                )
                .limit(50)  # ðŸ”¥ last 50 messages
                .all()
            )

        # ðŸ”¹ 2. Send history to client
        await websocket.send_json({
            "type": "history",
            "vendor_id": vendor_id,
            "data": [
                {
                    "id": m.id,
                    "direction": m.direction,
                    "sender": m.sender,
                    "receiver": m.receiver,
                    "message_body": m.message_body,
                    "media_urls": m.media_urls,
                    "latitude": m.latitude,
                    "longitude": m.longitude,
                    "agent_id": m.agent_id,
                    "seen_by": m.seen_by,
                    "created_at": m.created_at.isoformat()
                }
                for m in messages
            ]
        })

        # ðŸ”¹ 3. Keep socket alive
        while True:
            await websocket.receive_text()

    except WebSocketDisconnect:
        manager.disconnect(vendor_id, websocket)
        logger.info(f"WebSocket disconnected for vendor {vendor_id}")



@router.get("/recent/by-vendor")
async def get_recent_chats_by_vendor(vendor_id: str, limit: int = 50):

    with SessionLocal() as db:

        customer_number = case(
            (ChatHistory.direction == "incoming", ChatHistory.sender),
            else_=ChatHistory.receiver
        )

        subquery = db.query(
            func.max(ChatHistory.id).label("last_msg_id")
        ).filter(
            ChatHistory.vendor_id == vendor_id
        ).group_by(customer_number).subquery()

        messages = db.query(ChatHistory)\
            .join(subquery, ChatHistory.id == subquery.c.last_msg_id)\
            .order_by(ChatHistory.created_at.desc())\
            .limit(limit)\
            .all()

        return {
            "vendor_id": vendor_id,
            "total": len(messages),

            "data": [
                {
                    "chat_id": m.id,
                    "customer_number": m.sender if m.direction == "incoming" else m.receiver,
                    "direction": m.direction,
                    "last_message": m.message_body,

                    # ✅ LOCATION
                    "latitude": m.latitude,
                    "longitude": m.longitude,

                    "media_urls": m.media_urls,
                    "agent_id": m.agent_id,
                    "seen_by": m.seen_by,
                    "created_at": m.created_at.isoformat()
                }
                for m in messages
            ]
        }



@router.get("/messages/by-mobile")
async def get_messages_by_mobile(vendor_id: str, mobile_number: str, page: int = 1, limit: int = 20):

    offset = (page - 1) * limit
    whatsapp_number = normalize_whatsapp_number(mobile_number)

    with SessionLocal() as db:

        base_query = db.query(ChatHistory).filter(
            ChatHistory.vendor_id == vendor_id,
            or_(
                ChatHistory.sender == whatsapp_number,
                ChatHistory.receiver == whatsapp_number
            )
        )

        total = base_query.count()

        messages = base_query.order_by(
            ChatHistory.created_at.desc(),
            ChatHistory.id.desc()
        ).offset(offset).limit(limit).all()

        return {
            "vendor_id": vendor_id,
            "mobile_number": mobile_number,
            "page": page,
            "limit": limit,
            "total": total,

            "data": [
                {
                    "id": m.id,
                    "direction": m.direction,
                    "sender": m.sender,
                    "receiver": m.receiver,
                    "message_body": m.message_body,
                    "media_urls": m.media_urls,
                    "agent_id": m.agent_id,
                    "seen_by": m.seen_by,

                    # ✅ LOCATION ADDED
                    "latitude": m.latitude,
                    "longitude": m.longitude,

                    "created_at": m.created_at.isoformat()
                }
                for m in messages
            ]
        }
