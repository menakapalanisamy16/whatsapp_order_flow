import logging
import os
import time
import re
from uuid import uuid4
from config import LOG_FILE
import requests


os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def generate_safe_filename(original_name: str) -> str:
    timestamp = int(time.time())
    name = re.sub(r"\s+", "_", original_name.strip())
    name = re.sub(r"[^a-zA-Z0-9._-]", "", name)
    uid = uuid4().hex[:6]
    return f"{timestamp}_{uid}_{name}"



def normalize_whatsapp_number(mobile: str) -> str:
    """
    Converts 918754124578 -> whatsapp:+918754124578
    """
    mobile = mobile.strip()

    # remove any non-digits just in case
    mobile = "".join(filter(str.isdigit, mobile))

    return f"whatsapp:+{mobile}"








def download_twilio_media(
    media_url: str,
    auth_sid: str,
    auth_token: str,
    upload_dir: str,
    vendor_id: str
):
    """
    Downloads media from Twilio using Basic Auth
    Stores as: static/uploads/{vendor_id}/filename.ext
    """

    vendor_upload_dir = os.path.join(upload_dir, str(vendor_id))
    os.makedirs(vendor_upload_dir, exist_ok=True)

    response = requests.get(
        media_url,
        auth=(auth_sid, auth_token),
        timeout=10
    )
    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")
    ext = content_type.split("/")[-1] if "/" in content_type else "bin"

    filename = f"{uuid4().hex}.{ext}"
    file_path = os.path.join(vendor_upload_dir, filename)

    with open(file_path, "wb") as f:
        f.write(response.content)

    return filename, content_type


