"""SmartFund AI — Portfolio route"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
import json

router = APIRouter()

@router.get("/portfolio", response_class=HTMLResponse)
async def portfolio_page(request: Request):
    dg = request.app.state.data_gen
    portfolio = dg.get_portfolio()
    savings = dg.get_savings_growth()
    templates = request.app.state.templates
    template = templates.env.get_template("portfolio.html")
    content = template.render(
        request=request,
        portfolio=portfolio,
        alloc_json=json.dumps(portfolio["allocation"]),
        savings_json=json.dumps(savings),
    )
    return HTMLResponse(content)
