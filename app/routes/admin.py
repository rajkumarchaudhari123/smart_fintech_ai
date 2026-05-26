"""SmartFund AI — Admin route"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
import json

router = APIRouter()

@router.get("/admin", response_class=HTMLResponse)
async def admin_page(request: Request):
    dg = request.app.state.data_gen
    stats = dg.get_admin_stats()
    templates = request.app.state.templates
    template = templates.env.get_template("admin.html")
    content = template.render(
        request=request,
        stats=stats,
        revenue_json=json.dumps(stats["monthly_revenue"]),
        loan_dist_json=json.dumps(stats["loan_status_dist"]),
    )
    return HTMLResponse(content)
