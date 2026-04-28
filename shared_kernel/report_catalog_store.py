from __future__ import annotations

from datetime import datetime

from shared_kernel.persistence import get_connection


def append_report(session_id: str, file_type: str, file_path: str) -> None:
    with get_connection() as connection:
        connection.execute(
            'INSERT INTO report_catalog(session_id, file_type, file_path, created_at) VALUES (?, ?, ?, ?)',
            (session_id, file_type, file_path, datetime.utcnow().isoformat()),
        )
        connection.commit()


def list_reports(session_id: str) -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute(
            'SELECT file_type, file_path, created_at FROM report_catalog WHERE session_id = ? ORDER BY id DESC',
            (session_id,),
        ).fetchall()
    return [dict(row) for row in rows]
