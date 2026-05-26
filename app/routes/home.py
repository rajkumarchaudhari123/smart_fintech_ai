"""SmartFund AI — Home route"""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
router = APIRouter()

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    templates = request.app.state.templates
    template = templates.env.get_template("home.html")
    content = template.render(request=request)
    return HTMLResponse(content)
