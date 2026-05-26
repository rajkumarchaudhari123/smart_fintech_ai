"""SmartFund AI — Loan Eligibility route"""
from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse
import json

router = APIRouter()

@router.get("/loan", response_class=HTMLResponse)
async def loan_page(request: Request):
    templates = request.app.state.templates
    template = templates.env.get_template("loan.html")
    content = template.render(request=request, result=None)
    return HTMLResponse(content)

@router.post("/loan", response_class=HTMLResponse)
async def loan_predict(
    request: Request,
    salary: float = Form(...),
    expenses: float = Form(...),
    credit_score: int = Form(...),
    existing_emi: float = Form(0),
    age: int = Form(...),
    employment_type: str = Form("salaried"),
):
    from app.ml_models.loan_model import get_loan_model
    model = get_loan_model()
    result = model.predict({
        "salary": salary, "expenses": expenses, "credit_score": credit_score,
        "existing_emi": existing_emi, "age": age, "employment_type": employment_type,
    })
    templates = request.app.state.templates
    template = templates.env.get_template("loan.html")
    content = template.render(
        request=request,
        result=result,
        form={"salary": salary, "expenses": expenses, "credit_score": credit_score,
              "existing_emi": existing_emi, "age": age, "employment_type": employment_type},
    )
    return HTMLResponse(content)
