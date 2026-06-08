from database import SessionLocal
from models import Vendor, ChatHistory
from integrations.twilio_client import send_whatsapp_message
from constants import steps
from services.order_service import create_order
import json

sessions = {}


# =========================
# SESSION
# =========================
def get_session(phone: str):
    phone = phone.replace("whatsapp:", "").strip()

    if phone not in sessions:
        sessions[phone] = {
            "step": steps.START,
            "data": {}
        }

    return sessions[phone]


# =========================
# MEDIA
# =========================
def extract_media(data):
    try:
        count = int(data.get("NumMedia", 0))
    except:
        count = 0

    return [
        data.get(f"MediaUrl{i}")
        for i in range(count)
        if data.get(f"MediaUrl{i}")
    ]


# =========================
# SAVE CHAT
# =========================
def save_chat(db, vendor, phone, body, media, direction, lat=None, lng=None):
    chat = ChatHistory(
        vendor_id=vendor.caller_crm_vendor_id,  # ✅ safe for CRM038 type cases
        direction=direction,
        sender=phone if direction == "incoming" else vendor.sender_phone,
        receiver=vendor.sender_phone if direction == "incoming" else phone,
        message_body=body,
        media_urls=media,
        agent_id="BOT" if direction == "outgoing" else None,
        latitude=lat,
        longitude=lng
    )
    db.add(chat)
    db.commit()


# =========================
# SEND + SAVE
# =========================
def send_and_save(db, vendor, phone, message, lat=None, lng=None):
    print(f"📤 SEND → {phone}: {message}")

    send_whatsapp_message(vendor, phone, message)

    save_chat(db, vendor, phone, message, [], "outgoing", lat, lng)


# =========================
# MAIN HANDLER
# =========================
async def handle_whatsapp(data: dict):

    from_number = data.get("From")
    if not from_number:
        return {"status": "error", "message": "Missing From"}

    phone = from_number.replace("whatsapp:", "").strip()
    to_number = data.get("To")

    body = (data.get("Body") or "").strip()
    body_clean = body.lower()

    lat = data.get("Latitude") or data.get("LatitudeDegrees")
    lng = data.get("Longitude") or data.get("LongitudeDegrees")

    media = extract_media(data)
    session = get_session(phone)

    with SessionLocal() as db:

        vendor = db.query(Vendor).filter(
            Vendor.sender_phone == to_number
        ).first()

        if not vendor:
            return {"status": "vendor_not_found"}

        # SAVE INCOMING
        save_chat(db, vendor, phone, body, media, "incoming", lat, lng)

        # =========================
        # GREETING
        # =========================
        if body_clean in ["hi", "hello", "hey", "start"]:
            session["step"] = steps.ASK_ISSUE
            session["data"] = {}

            send_and_save(db, vendor, phone,
                "👋 Hi! Welcome 😊 How can I help you?"
            )
            return {"status": "ok"}

        # =========================
        # START
        # =========================
        if session["step"] == steps.START:
            session["step"] = steps.ASK_ISSUE

            send_and_save(db, vendor, phone,
                "👋 How can I help you today?"
            )
            return {"status": "ok"}

        # =========================
        # ISSUE
        # =========================
        if session["step"] == steps.ASK_ISSUE:
            session["data"]["issue"] = body
            session["step"] = steps.ASK_LOCATION

            send_and_save(db, vendor, phone,
                "📍 Send LIVE location from WhatsApp"
            )
            return {"status": "ok"}

        # =========================
        # LOCATION → ORDER
        # =========================
        if session["step"] == steps.ASK_LOCATION:

            if not lat or not lng:
                send_and_save(db, vendor, phone,
                    "⚠️ Please send LIVE location"
                )
                return {"status": "ok"}

            try:
                lat = float(lat)
                lng = float(lng)
            except:
                send_and_save(db, vendor, phone,
                    "❌ Invalid location"
                )
                return {"status": "error"}

            api = create_order({
                "address": f"{lat},{lng}",
                "customer_name": phone,
                "customer_number": phone,
                "lat": lat,
                "lng": lng,
                "media_urls": media
            })

            print("🔥 ORDER RESPONSE:", api)

            # ✅ FIX: handle string wrapped JSON
            if api and isinstance(api.get("error"), str):
                try:
                    api = json.loads(api["error"])
                except:
                    pass

            if not api or not api.get("success"):
                send_and_save(db, vendor, phone,
                    "❌ Order creation failed. Try again."
                )
                return {"status": "error"}

            order = api.get("order_creation", {})

            session["step"] = steps.PAYMENT

            send_and_save(db, vendor, phone,
                f"✅ Order Created\n"
                f"🆔 {order.get('order_id')}\n"
                f"💳 {order.get('razorpay_payment_link')}"
            )

            return {"status": "ok"}

        # =========================
        # PAYMENT
        # =========================
        send_and_save(db, vendor, phone,
            "💳 Please complete payment using the link."
        )

        return {"status": "ok"}