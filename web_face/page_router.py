from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["web"])


@router.get("/", response_class=HTMLResponse)
async def dashboard_page() -> HTMLResponse:
    with open("web_face/dashboard.html", "r", encoding="utf-8") as file:
        return HTMLResponse(content=file.read())
