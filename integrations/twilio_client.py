from twilio.rest import Client
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER


def send_whatsapp_message(vendor, to, message):
    try:
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

        from_number = TWILIO_WHATSAPP_NUMBER

        # ✅ ensure format
        if not to.startswith("whatsapp:"):
            to = f"whatsapp:{to}"

        print("📤 FROM:", from_number)
        print("📤 TO:", to)
        print("📩 MSG:", message)

        msg = client.messages.create(
            from_=from_number,
            to=to,
            body=message
        )

        print("✅ SENT SID:", msg.sid)

        return {"status": "sent", "sid": msg.sid}

    except Exception as e:
        print("❌ TWILIO ERROR:", str(e))
        return {"status": "error", "message": str(e)}