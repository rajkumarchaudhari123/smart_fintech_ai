"""
SmartFund AI — Loan Eligibility API
ML-powered loan prediction using Logistic Regression + Random Forest ensemble
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, validator
from typing import Optional
import logging

from app.ml.loan_model import LoanPredictor

logger = logging.getLogger(__name__)
router = APIRouter()

# Singleton ML model instance (loaded once at startup)
_predictor: Optional[LoanPredictor] = None


def get_predictor() -> LoanPredictor:
    global _predictor
    if _predictor is None:
        _predictor = LoanPredictor()
        _predictor.load_or_train()
    return _predictor


# ─── SCHEMAS ─────────────────────────────────────────────────────────────────
class LoanRequest(BaseModel):
    salary: float = Field(..., gt=0, description="Monthly gross salary in INR")
    expenses: float = Field(..., gt=0, description="Monthly expenses in INR")
    credit_score: int = Field(..., ge=300, le=900, description="CIBIL credit score")
    existing_loans: float = Field(default=0, ge=0, description="Existing monthly EMIs in INR")
    age: int = Field(..., ge=18, le=70, description="Applicant age in years")
    employment_type: str = Field(default="salaried", description="salaried | self_employed | business")
    loan_amount: Optional[float] = Field(default=None, description="Requested loan amount (optional)")

    @validator("expenses")
    def expenses_less_than_salary(cls, v, values):
        if "salary" in values and v >= values["salary"]:
            raise ValueError("Expenses cannot exceed salary")
        return v


class LoanResponse(BaseModel):
    eligible: bool
    probability: float = Field(..., description="Approval probability 0-100")
    risk_level: str = Field(..., description="Low | Medium | High")
    max_loan_amount: float
    suggested_emi: float
    tenure_months: int
    interest_rate: float
    reason: str
    model_confidence: float
    debt_to_income_ratio: float


# ─── ENDPOINTS ────────────────────────────────────────────────────────────────
@router.post("/predict", response_model=LoanResponse, summary="Predict loan eligibility")
async def predict_loan(request: LoanRequest):
    """
    Runs an ensemble ML prediction (Logistic Regression + Random Forest)
    to determine loan eligibility, risk, and optimal terms.
    """
    try:
        predictor = get_predictor()
        result = predictor.predict(request.dict())
        return result
    except Exception as e:
        logger.error(f"Loan prediction error: {e}")
        raise HTTPException(status_code=500, detail=f"Prediction failed: {str(e)}")


@router.get("/factors", summary="Get loan eligibility factors")
async def get_factors():
    """Returns the key factors that influence loan eligibility decisions."""
    return {
        "primary_factors": [
            {"factor": "Credit Score", "weight": 0.35, "description": "CIBIL score 750+ is ideal"},
            {"factor": "Debt-to-Income Ratio", "weight": 0.30, "description": "Should be below 40%"},
            {"factor": "Employment Stability", "weight": 0.20, "description": "2+ years preferred"},
            {"factor": "Monthly Savings", "weight": 0.15, "description": "At least 20% of income"},
        ],
        "score_ranges": {
            "excellent": {"min": 750, "max": 900, "approval_rate": "95%"},
            "good": {"min": 700, "max": 749, "approval_rate": "80%"},
            "fair": {"min": 650, "max": 699, "approval_rate": "60%"},
            "poor": {"min": 300, "max": 649, "approval_rate": "25%"},
        }
    }


@router.get("/history/{user_id}", summary="Get loan application history")
async def get_loan_history(user_id: str):
    """Returns demo loan application history for a user."""
    # Demo data — replace with real DB query
    return {
        "user_id": user_id,
        "applications": [
            {"id": "L001", "date": "2026-01-15", "amount": 500000, "status": "approved", "emi": 12500},
            {"id": "L002", "date": "2025-08-20", "amount": 200000, "status": "approved", "emi": 5200},
            {"id": "L003", "date": "2025-03-10", "amount": 1000000, "status": "rejected", "reason": "High DTI ratio"},
        ]
    }
