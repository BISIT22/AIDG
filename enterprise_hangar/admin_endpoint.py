from __future__ import annotations

from fastapi import APIRouter, Depends

from enterprise_hangar.auth_gate import require_admin_api_key
from enterprise_hangar.job_board import get_job
from shared_kernel.session_store import get_session

router = APIRouter(tags=['enterprise-admin'])


@router.get('/admin/session/{session_id}', dependencies=[Depends(require_admin_api_key)])
async def inspect_session(session_id: str):
    session = get_session(session_id)
    return {'found': bool(session), 'session': session.model_dump(mode='json') if session else None}


@router.get('/admin/job/{job_id}', dependencies=[Depends(require_admin_api_key)])
async def inspect_job(job_id: str):
    job = get_job(job_id)
    return {'found': bool(job), 'job': job.model_dump() if job else None}
