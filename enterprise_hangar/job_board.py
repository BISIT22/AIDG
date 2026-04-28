from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import uuid4

from pydantic import BaseModel, Field

from enterprise_hangar.persistent_job_store import save_job, update_job_record


class BackgroundJob(BaseModel):
    job_id: str = Field(default_factory=lambda: uuid4().hex)
    status: str = 'queued'
    created_at: datetime = Field(default_factory=datetime.utcnow)
    session_id: Optional[str] = None
    detail: str = ''


_JOB_STORE: dict[str, BackgroundJob] = {}


def create_job(detail: str = '', owner_id: str | None = None, role: str | None = None) -> BackgroundJob:
    job = BackgroundJob(detail=detail)
    _JOB_STORE[job.job_id] = job
    save_job(job, owner_id=owner_id, role=role)
    return job


def update_job(job_id: str, *, status: str, session_id: str | None = None, detail: str = '') -> None:
    job = _JOB_STORE.get(job_id)
    if job:
        job.status = status
        job.detail = detail
        if session_id:
            job.session_id = session_id
    update_job_record(job_id, status=status, session_id=session_id, detail=detail)


def get_job(job_id: str) -> Optional[BackgroundJob]:
    return _JOB_STORE.get(job_id)
