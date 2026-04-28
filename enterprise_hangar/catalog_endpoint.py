from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from enterprise_hangar.rbac import AuthUser, require_roles
from shared_kernel.persistent_session_store import get_session_persistent
from shared_kernel.report_catalog_store import list_reports

router = APIRouter(tags=['catalog'])


@router.get('/catalog/session/{session_id}')
async def get_session_catalog(session_id: str, user: AuthUser = Depends(require_roles('manager', 'admin', 'analyst'))):
    session = get_session_persistent(session_id)
    if not session:
        raise HTTPException(status_code=404, detail='Сессия не найдена')
    return {
        'session_id': session_id,
        'reports': list_reports(session_id),
        'dataset_type': session.ai_plan.dataset_type,
        'created_at': session.created_at,
    }
