from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, BackgroundTasks, Depends, File, HTTPException, Request, UploadFile

from enterprise_hangar.job_board import create_job
from enterprise_hangar.rbac import AuthUser, require_roles
from enterprise_hangar.worker_service import run_pipeline_job
from shared_kernel.contracts import UploadAcceptedResponse
from shared_kernel.observability import get_logger
from shared_kernel.rate_limiter import enforce_rate_limit

router = APIRouter(tags=["upload"])
logger = get_logger(__name__)


@router.post('/upload', response_model=UploadAcceptedResponse)
async def upload_file(
    request: Request,
    background_tasks: BackgroundTasks,
    _: None = Depends(enforce_rate_limit),
    user: AuthUser = Depends(require_roles('analyst', 'manager', 'admin')),
    file: UploadFile = File(...),
):
    content = await file.read()
    job = create_job(detail='Файл поставлен в очередь', owner_id=user.user_id, role=user.role)
    background_tasks.add_task(run_pipeline_job, job.job_id, file.filename or 'dataset', file.content_type or '', content, user.user_id, user.role)
    return UploadAcceptedResponse(job_id=job.job_id, status=job.status, detail=job.detail)
