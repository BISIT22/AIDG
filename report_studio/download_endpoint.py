from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from shared_kernel.session_store import get_session

router = APIRouter(tags=["report"])


@router.get("/download/{session_id}")
async def download_report(session_id: str):
    session = get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Сессия не найдена")

    if session.pdf_path and session.pdf_path.exists():
        return FileResponse(session.pdf_path, media_type="application/pdf", filename=session.pdf_path.name)

    if session.fallback_archive_path and session.fallback_archive_path.exists():
        return FileResponse(session.fallback_archive_path, media_type="application/zip", filename=session.fallback_archive_path.name)

    raise HTTPException(status_code=404, detail="Отчёт ещё не готов")
