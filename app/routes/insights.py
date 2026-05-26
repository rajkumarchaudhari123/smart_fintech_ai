"""SmartFund AI — Insights route"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse

router = APIRouter()

@router.get("/insights", response_class=HTMLResponse)
async def insights_page(request: Request):
    dg = request.app.state.data_gen
    templates = request.app.state.templates
    template = templates.env.get_template("insights.html")
    content = template.render(request=request, insights=dg.get_insights(), user=dg.get_user())
    return HTMLResponse(content)
