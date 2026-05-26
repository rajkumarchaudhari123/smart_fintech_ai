"""
SmartFund AI — Stock Recommendation API
AI-driven stock picks based on user financial profile and risk tolerance
"""

from fastapi import APIRouter, Query
from pydantic import BaseModel, Field
from typing import List, Optional
import random
import math

router = APIRouter()

# ─── DEMO MARKET DATA ────────────────────────────────────────────────────────
STOCK_UNIVERSE = {
    "TCS":      {"name": "Tata Consultancy Services", "sector": "IT",       "risk": "low",    "base": 3842, "pe": 28, "dividend": 1.8},
    "INFY":     {"name": "Infosys Ltd",                "sector": "IT",       "risk": "low",    "base": 1789, "pe": 24, "dividend": 2.1},
    "HDFC":     {"name": "HDFC Bank",                  "sector": "Finance",  "risk": "low",    "base": 1654, "pe": 19, "dividend": 1.2},
    "WIPRO":    {"name": "Wipro Ltd",                  "sector": "IT",       "risk": "low",    "base": 487,  "pe": 22, "dividend": 0.9},
    "RELIANCE": {"name": "Reliance Industries",        "sector": "Energy",   "risk": "medium", "base": 2934, "pe": 26, "dividend": 0.4},
    "TATAMOTORS":{"name": "Tata Motors",               "sector": "Auto",     "risk": "medium", "base": 1024, "pe": 14, "dividend": 0.0},
    "ICICIBANK":{"name": "ICICI Bank",                 "sector": "Finance",  "risk": "medium", "base": 1287, "pe": 17, "dividend": 0.8},
    "NVDA":     {"name": "NVIDIA Corp",                "sector": "Tech",     "risk": "high",   "base": 138,  "pe": 52, "dividend": 0.1},
    "TSLA":     {"name": "Tesla Inc",                  "sector": "EV",       "risk": "high",   "base": 248,  "pe": 65, "dividend": 0.0},
    "ADANI":    {"name": "Adani Enterprises",          "sector": "Infra",    "risk": "high",   "base": 2387, "pe": 45, "dividend": 0.2},
}


# ─── SCHEMAS ─────────────────────────────────────────────────────────────────
class StockRecommendRequest(BaseModel):
    monthly_income: float = Field(..., gt=0)
    monthly_savings: float = Field(..., gt=0)
    risk_tolerance: str = Field(..., description="low | medium | high")
    investment_goal: str = Field(..., description="wealth_creation | retirement | emergency | tax_saving")
    investment_horizon_years: int = Field(default=5, ge=1, le=30)
    existing_investments: Optional[float] = Field(default=0)


class StockCard(BaseModel):
    symbol: str
    name: str
    sector: str
    current_price: float
    price_change_pct: float
    risk_level: str
    ai_confidence: float
    recommendation: str  # BUY | HOLD | SAFE | AVOID
    suggested_allocation_pct: float
    monthly_sip_suggestion: float
    pe_ratio: float
    dividend_yield: float
    ai_rationale: str


class RecommendationResponse(BaseModel):
    recommendations: List[StockCard]
    portfolio_summary: dict
    ai_insights: List[str]
    suggested_total_investment: float


# ─── HELPERS ─────────────────────────────────────────────────────────────────
def _simulate_price_change(base: float) -> tuple[float, float]:
    """Simulate realistic daily price movement."""
    change_pct = round(random.uniform(-3.5, 5.0), 2)
    current = round(base * (1 + change_pct / 100), 2)
    return current, change_pct


def _calculate_confidence(stock: dict, risk_tolerance: str) -> float:
    """Score AI confidence based on risk alignment."""
    risk_map = {"low": 0, "medium": 1, "high": 2}
    user_risk = risk_map.get(risk_tolerance, 1)
    stock_risk = risk_map.get(stock["risk"], 1)
    alignment = 1 - abs(user_risk - stock_risk) * 0.15
    base_confidence = random.uniform(0.70, 0.95)
    return round(min(0.97, base_confidence * alignment), 2)


def _get_recommendation(confidence: float, risk: str, user_risk: str) -> str:
    if confidence > 0.85 and risk == user_risk:
        return "BUY"
    elif confidence > 0.75:
        return "HOLD"
    elif confidence > 0.65:
        return "SAFE"
    else:
        return "AVOID"


def _generate_rationale(symbol: str, stock: dict, recommendation: str) -> str:
    rationales = {
        "BUY": f"{stock['name']} shows strong fundamentals with P/E {stock['pe']}x and consistent earnings growth. Technical indicators suggest upward momentum.",
        "HOLD": f"Maintain current {stock['name']} position. Sector outlook stable; await Q2 results before increasing allocation.",
        "SAFE": f"{stock['name']} offers {stock['dividend']}% dividend yield as a defensive holding. Good for capital preservation.",
        "AVOID": f"High volatility detected in {stock['sector']} sector. Consider reducing {stock['name']} exposure temporarily.",
    }
    return rationales.get(recommendation, "")


# ─── ENDPOINTS ────────────────────────────────────────────────────────────────
@router.post("/recommend", response_model=RecommendationResponse)
async def recommend_stocks(request: StockRecommendRequest):
    """
    AI-powered personalized stock recommendations based on financial profile.
    Uses risk profiling + sector diversification + confidence scoring.
    """
    # Filter and score stocks
    risk_priority = {
        "low": ["low", "medium"],
        "medium": ["low", "medium", "high"],
        "high": ["medium", "high"],
    }
    eligible_risks = risk_priority.get(request.risk_tolerance, ["low", "medium"])
    candidates = {k: v for k, v in STOCK_UNIVERSE.items() if v["risk"] in eligible_risks}

    # Build recommendations
    monthly_invest = min(request.monthly_savings * 0.7, request.monthly_savings)
    recommendations = []
    sectors_picked = set()
    total_allocation = 0

    for symbol, stock in candidates.items():
        if len(recommendations) >= 6:
            break
        # Ensure sector diversification
        if stock["sector"] in sectors_picked and len(recommendations) > 2:
            continue

        price, change = _simulate_price_change(stock["base"])
        confidence = _calculate_confidence(stock, request.risk_tolerance)
        recommendation = _get_recommendation(confidence, stock["risk"], request.risk_tolerance)

        if recommendation == "AVOID":
            continue

        # Allocation logic: higher confidence → higher allocation
        alloc_pct = round(confidence * 25, 1)
        total_allocation += alloc_pct
        sip = round((monthly_invest * alloc_pct / 100) / 500) * 500  # Round to nearest ₹500

        recommendations.append(StockCard(
            symbol=symbol,
            name=stock["name"],
            sector=stock["sector"],
            current_price=price,
            price_change_pct=change,
            risk_level=stock["risk"],
            ai_confidence=confidence * 100,
            recommendation=recommendation,
            suggested_allocation_pct=alloc_pct,
            monthly_sip_suggestion=sip,
            pe_ratio=stock["pe"],
            dividend_yield=stock["dividend"],
            ai_rationale=_generate_rationale(symbol, stock, recommendation),
        ))
        sectors_picked.add(stock["sector"])

    # Normalize allocations to 100%
    if recommendations and total_allocation > 0:
        for r in recommendations:
            r.suggested_allocation_pct = round(r.suggested_allocation_pct / total_allocation * 100, 1)

    # Portfolio summary
    avg_confidence = sum(r.ai_confidence for r in recommendations) / max(len(recommendations), 1)

    return RecommendationResponse(
        recommendations=recommendations,
        portfolio_summary={
            "total_stocks": len(recommendations),
            "sectors": list({r.sector for r in recommendations}),
            "avg_ai_confidence": round(avg_confidence, 1),
            "risk_distribution": {
                "low": sum(1 for r in recommendations if r.risk_level == "low"),
                "medium": sum(1 for r in recommendations if r.risk_level == "medium"),
                "high": sum(1 for r in recommendations if r.risk_level == "high"),
            }
        },
        ai_insights=[
            f"Based on your ₹{int(monthly_invest):,}/month savings, suggested monthly SIP: ₹{int(sum(r.monthly_sip_suggestion for r in recommendations)):,}",
            f"Your risk profile matches {len(recommendations)} quality stocks across {len({r.sector for r in recommendations})} sectors",
            "IT sector allocation provides growth potential with moderate volatility",
            "Consider index fund allocation for remaining 30% of investable surplus",
        ],
        suggested_total_investment=round(monthly_invest * 0.65, -2),
    )


@router.get("/market-summary")
async def get_market_summary():
    """Returns simulated live market data."""
    return {
        "indices": {
            "NIFTY_50": {"value": 24318.45, "change": +0.78, "direction": "up"},
            "SENSEX":   {"value": 79847.22, "change": +0.82, "direction": "up"},
            "BANK_NIFTY":{"value": 52341.10, "change": -0.31, "direction": "down"},
        },
        "market_mood": "Bullish",
        "top_gainers": ["NVDA", "TCS", "ICICIBANK"],
        "top_losers": ["TSLA", "ADANI"],
        "last_updated": "2026-05-22T10:30:00Z",
    }


@router.get("/trending")
async def get_trending_stocks():
    """Returns currently trending stocks with AI signals."""
    return [
        {"symbol": s, "name": d["name"], "sector": d["sector"],
         "price": round(d["base"] * random.uniform(0.98, 1.04), 2),
         "signal": random.choice(["BULLISH", "NEUTRAL", "BEARISH"])}
        for s, d in list(STOCK_UNIVERSE.items())[:6]
    ]
