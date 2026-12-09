from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database import Base, engine
from app.migrations import run_safe_migrations
import app.models  # Ensures all models are registered in SQLAlchemy metadata
from app.routers import (
    auth,
    listings,
    requirements,
    matches,
    orders,
    transport,
    tracking,
    fleet,
    chat,
    issues,
    admin,
    voice,
    locations,
    otp,
    payments,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Automatically create tables in development if they don't exist and apply safe column migrations
    Base.metadata.create_all(bind=engine)
    run_safe_migrations(engine)
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="AgriWaste Exchange API - Complete Biomass Monetization & Rural Aggregation Platform",
    lifespan=lifespan,
)

# Enable CORS for mobile & web apps (configurable via CORS_ORIGINS env var)
cors_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()] if settings.CORS_ORIGINS != "*" else ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "project": "AgriWaste Exchange API",
        "status": "online",
        "documentation": "/docs",
        "version": settings.VERSION,
        "modules": [
            "auth", "farmer_listings", "buyer_requirements",
            "smart_matching", "multi_farmer_orders", "transporter_logistics",
            "dispute_management", "admin_portal"
        ]
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "connected",
        "version": settings.VERSION,
    }


# Include All Routers for Weeks 1 to 8
app.include_router(auth.router, prefix=settings.API_V1_STR)
app.include_router(listings.router, prefix=settings.API_V1_STR)
app.include_router(requirements.router, prefix=settings.API_V1_STR)
app.include_router(matches.router, prefix=settings.API_V1_STR)
app.include_router(orders.router, prefix=settings.API_V1_STR)
app.include_router(transport.router, prefix=settings.API_V1_STR)
app.include_router(tracking.router, prefix=settings.API_V1_STR)
app.include_router(fleet.router, prefix=settings.API_V1_STR)
app.include_router(chat.router, prefix=settings.API_V1_STR)
app.include_router(issues.router, prefix=settings.API_V1_STR)
app.include_router(admin.router, prefix=settings.API_V1_STR)
app.include_router(voice.router, prefix=settings.API_V1_STR)
app.include_router(locations.router, prefix=settings.API_V1_STR)
app.include_router(otp.router, prefix=settings.API_V1_STR)
app.include_router(payments.router, prefix=settings.API_V1_STR)
