from __future__ import annotations

from datetime import datetime
from typing import Optional

from shared_kernel.persistence import get_connection


def save_job(job, owner_id: str | None = None, role: str | None = None) -> None:
    with get_connection() as connection:
        connection.execute(
            'INSERT OR REPLACE INTO jobs(job_id, status, created_at, updated_at, session_id, detail, owner_id, role) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (job.job_id, job.status, job.created_at.isoformat(), datetime.utcnow().isoformat(), job.session_id, job.detail, owner_id, role),
        )
        connection.commit()


def update_job_record(job_id: str, status: str, session_id: str | None = None, detail: str = '') -> None:
    with get_connection() as connection:
        connection.execute(
            'UPDATE jobs SET status = ?, updated_at = ?, session_id = COALESCE(?, session_id), detail = ? WHERE job_id = ?',
            (status, datetime.utcnow().isoformat(), session_id, detail, job_id),
        )
        connection.commit()


def get_job_record(job_id: str) -> Optional[dict]:
    with get_connection() as connection:
        row = connection.execute('SELECT * FROM jobs WHERE job_id = ?', (job_id,)).fetchone()
    return dict(row) if row else None
