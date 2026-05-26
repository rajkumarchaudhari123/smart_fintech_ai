"""
SmartFund AI — FastAPI Application
Pure Python fintech platform: no database, Jinja2 templates, ML-powered predictions
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os

from app.routes import home, dashboard, loan, stocks, insights, portfolio, chatbot, admin
from app.utils.data_generator import DataGenerator

# ─── INIT ────────────────────────────────────────────────────────────────────
app = FastAPI(title="SmartFund AI", version="1.0.0", docs_url="/api/docs")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Static files & templates
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
app.mount("/static", StaticFiles(directory=os.path.join(BASE_DIR, "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(BASE_DIR, "templates"))
# Expose helpful Python builtins to templates and share with routes
templates.env.globals["str"] = str
app.state.templates = templates
app.state.data_gen = DataGenerator()

# ─── ROUTERS ─────────────────────────────────────────────────────────────────
app.include_router(home.router)
app.include_router(dashboard.router)
app.include_router(loan.router)
app.include_router(stocks.router)
app.include_router(insights.router)
app.include_router(portfolio.router)
app.include_router(chatbot.router)
app.include_router(admin.router)


if __name__ == "__main__":
    # Respect PORT env var for hosting platforms like Railway
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("app.main:app", host="0.0.0.0", port=port, reload=True)
