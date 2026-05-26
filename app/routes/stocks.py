"""SmartFund AI — Stocks route"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
import json

router = APIRouter()

@router.get("/stocks", response_class=HTMLResponse)
async def stocks_page(request: Request):
    dg = request.app.state.data_gen
    stocks = dg.get_stocks()
    trend = dg.get_stock_trend()
    templates = request.app.state.templates
    template = templates.env.get_template("stocks.html")
    content = template.render(request=request, stocks=stocks, trend_json=json.dumps(trend))
    return HTMLResponse(content)
