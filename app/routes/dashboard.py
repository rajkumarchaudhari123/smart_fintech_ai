"""SmartFund AI — Dashboard route"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
import json

router = APIRouter()

@router.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    dg = request.app.state.data_gen
    user = dg.get_user()
    monthly = dg.get_monthly_summary()
    portfolio = dg.get_portfolio()
    insights = dg.get_insights()[:4]
    transactions = dg.get_transactions(10)
    templates = request.app.state.templates
    template = templates.env.get_template("dashboard.html")
    content = template.render(
        request=request,
        user=user,
        monthly_json=json.dumps(monthly),
        portfolio=portfolio,
        portfolio_alloc_json=json.dumps(portfolio["allocation"]),
        insights=insights,
        transactions=transactions,
    )
    return HTMLResponse(content)
