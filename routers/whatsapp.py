from fastapi import APIRouter, Request
from services.whatsapp_service import handle_whatsapp

router = APIRouter(prefix="/webhook", tags=["WhatsApp"])


@router.post("/whatsapp")
async def whatsapp_webhook(request: Request):

    # 🔥 FIRST TRY FORM
    form = await request.form()
    data = dict(form)

    # 🔥 IF EMPTY → fallback to raw body parsing
    if not data:
        raw = await request.body()
        print("🔥 RAW BODY:", raw)

        # Twilio fallback parsing
        try:
            import urllib.parse
            data = dict(urllib.parse.parse_qsl(raw.decode()))
        except:
            data = {}

    print("🔥 FINAL TWILIO DATA:", data)

    return await handle_whatsapp(data)
@router.get("/test-twilio")
def test_twilio():
    from integrations.twilio_client import send_whatsapp_message
    from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER

    dummy_vendor = type("obj", (), {
        "auth_sid": TWILIO_ACCOUNT_SID,
        "auth_token": TWILIO_AUTH_TOKEN,
        "sender_phone": TWILIO_WHATSAPP_NUMBER
    })

    return send_whatsapp_message(
        dummy_vendor,
        "whatsapp:+919345493649",
        "🔥 TEST MESSAGE FROM BOT"
    )
@router.post("/status")
async def status_callback(request: Request):
    form = await request.form()
    data = dict(form)

    print("? DELIVERY STATUS:", data)

    return {"status": "ok"}