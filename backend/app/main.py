"""
SmartFund AI - FastAPI Backend
Production-grade financial AI platform API
"""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import logging
from contextlib import asynccontextmanager

from app.api import loan, stock, risk, insights, portfolio, admin, auth
from app.core.config import settings
from app.core.database import init_db
from app.core.logger import setup_logger

# ─── LOGGER ──────────────────────────────────────────────────────────────────
logger = setup_logger(__name__)


# ─── LIFESPAN ────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup/shutdown lifecycle manager."""
    logger.info("🚀 SmartFund AI backend starting...")
    await init_db()
    logger.info("✅ Database initialized")
    yield
    logger.info("🛑 SmartFund AI backend shutting down...")


# ─── APP ─────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="SmartFund AI API",
    description="AI-powered financial platform — loan eligibility, stock recommendations, risk analysis",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    lifespan=lifespan,
)

# ─── MIDDLEWARE ───────────────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1000)

# ─── ROUTERS ─────────────────────────────────────────────────────────────────
app.include_router(auth.router,      prefix="/api/auth",      tags=["Authentication"])
app.include_router(loan.router,      prefix="/api/loan",      tags=["Loan Eligibility"])
app.include_router(stock.router,     prefix="/api/stock",     tags=["Stock Recommendations"])
app.include_router(risk.router,      prefix="/api/risk",      tags=["Risk Analysis"])
app.include_router(insights.router,  prefix="/api/insights",  tags=["AI Insights"])
app.include_router(portfolio.router, prefix="/api/portfolio", tags=["Portfolio"])
app.include_router(admin.router,     prefix="/api/admin",     tags=["Admin"])


# ─── HEALTH CHECK ────────────────────────────────────────────────────────────
@app.get("/api/health", tags=["Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": "SmartFund AI",
        "version": "1.0.0",
        "models_loaded": True,
    }


@app.get("/", tags=["Root"])
async def root():
    return {"message": "SmartFund AI API v1.0.0 — /api/docs for documentation"}


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info",
    )
