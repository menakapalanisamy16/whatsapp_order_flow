from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from database import Base
import datetime


# =========================
# VENDOR TABLE
# =========================
class Vendor(Base):
    __tablename__ = "vendors"

    id = Column(Integer, primary_key=True, index=True)
    caller_crm_vendor_id = Column(String(100), unique=True, index=True)
    sender_phone = Column(String(50), index=True)

    auth_sid = Column(String(255))
    auth_token = Column(String(255))

    status = Column(Integer, default=1)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# =========================
# CHAT HISTORY
# =========================
class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(String(100), nullable=True)

    vendor_id = Column(String(20), nullable=False)
    direction = Column(String(20))  # incoming / outgoing

    sender = Column(String(50), index=True)
    receiver = Column(String(50), index=True)

    message_body = Column(String(1000), nullable=True)
    latitude = Column(Float, nullable=True)
    longitude = Column(Float, nullable=True)
    # multiple media URLs
    media_urls = Column(JSON, nullable=True)

    seen_by = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.datetime.utcnow)


# =========================
# ORDER TABLE
# =========================
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)

    vendor_id = Column(String(50), index=True)
    phone = Column(String(50), index=True)

    issue = Column(String(1000))

    latitude = Column(Float)
    longitude = Column(Float)

    payment_link = Column(String(500), nullable=True)

    status = Column(String(50), default="PENDING")

    created_at = Column(DateTime, default=datetime.datetime.utcnow)