import requests
from constants.settings import SERVICE_ID, DEFAULT_AMOUNT, ORDER_API_URL

def create_order(data):
    try:
        payload = {
            "address": data["address"],
            "customer_name": data["customer_name"],
            "customer_number": data["customer_number"],
            "latitude": data["lat"],
            "longitude": data["lng"],
            "payment_method": "RAZORPAY",
            "is_paid": False,
            "no_razorpay": False,
            "no_assignment": True,
            "razorpay_link": True,
            "items": [
                {
                    "type": "SERVICE",
                    "service_id": SERVICE_ID,
                    "quantity": 1,
                    "amount": DEFAULT_AMOUNT,
                    "media": [
                        {
                            "media_type": "image",
                            "url": url,
                            "is_primary": True
                        }
                        for url in data.get("media_urls", [])
                        if url
                    ]
                }
            ]
        }

        print("📦 ORDER PAYLOAD:", payload)

        res = requests.post(ORDER_API_URL, json=payload, timeout=15)

        print("📦 STATUS:", res.status_code)
        print("📦 RESPONSE:", res.text)

        if res.status_code != 200:
            return {"success": False, "error": res.text}

        try:
            return res.json()
        except Exception:
            return {"success": False, "error": "Invalid JSON", "raw": res.text}

    except Exception as e:
        return {"success": False, "error": str(e)}