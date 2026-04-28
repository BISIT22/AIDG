from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from enterprise_hangar.persistent_job_store import get_job_record
from enterprise_hangar.rbac import AuthUser, require_roles

router = APIRouter(tags=['jobs'])


@router.get('/job/{job_id}')
async def get_job_status(job_id: str, user: AuthUser = Depends(require_roles('analyst', 'manager', 'admin'))):
    job = get_job_record(job_id)
    if not job:
        raise HTTPException(status_code=404, detail='Job не найден')
    if job.get('owner_id') not in {None, user.user_id} and user.role != 'admin':
        raise HTTPException(status_code=403, detail='Недостаточно прав на просмотр job')
    return job
