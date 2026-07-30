"""
FastAPI Application Entry Point
AI-Based Cyber Threat Detection System
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import init_db
from app.api import auth, dashboard, threats, reports, alerts, websocket

app = FastAPI(
    title="CyberShield AI — Threat Detection API",
    description="AI-powered network threat detection and classification system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# ─── CORS ─────────────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Routers ──────────────────────────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(threats.router)
app.include_router(reports.router)
app.include_router(alerts.router)
app.include_router(websocket.router)


@app.on_event("startup")
async def on_startup():
    """Initialize database and seed admin user on first run."""
    init_db()
    await seed_admin()


async def seed_admin():
    from app.core.database import SessionLocal
    from app.models.models import User
    from app.core.security import hash_password
    from app.core.config import settings

    db = SessionLocal()
    try:
        existing = db.query(User).filter(User.username == settings.ADMIN_USERNAME).first()
        if not existing:
            admin = User(
                username=settings.ADMIN_USERNAME,
                email=settings.ADMIN_EMAIL,
                hashed_password=hash_password(settings.ADMIN_PASSWORD),
                role="admin",
                is_active=True
            )
            db.add(admin)
            db.commit()
            print(f"[INIT] Admin user created: {settings.ADMIN_USERNAME}")
        else:
            print(f"[INIT] Admin user already exists: {settings.ADMIN_USERNAME}")
    finally:
        db.close()


@app.get("/")
async def root():
    return {
        "service": "CyberShield AI Threat Detection",
        "version": "1.0.0",
        "status":  "operational",
        "docs":    "/docs"
    }


@app.get("/health")
async def health():
    return {"status": "healthy"}
