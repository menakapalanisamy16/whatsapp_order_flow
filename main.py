from fastapi import FastAPI
from database import Base, engine

# Routers
from routers import vendor, chat, whatsapp

app = FastAPI(title="WhatsApp Service Booking API")

# =========================
# CREATE TABLES
# =========================
Base.metadata.create_all(bind=engine)

# =========================
# INCLUDE ROUTERS
# =========================
app.include_router(vendor.router)
app.include_router(chat.router)
app.include_router(whatsapp.router)



# =========================
# HEALTH CHECK
# =========================
@app.get("/")
def root():
    return {"message": "API is running 🚀"}