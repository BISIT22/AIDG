from __future__ import annotations

from datetime import datetime
from typing import Optional

from shared_kernel.contracts import PipelineResult
from shared_kernel.persistence import dumps_payload, get_connection, loads_payload


def save_session_persistent(result: PipelineResult, owner_id: str | None = None, role: str | None = None) -> None:
    payload = result.model_dump(mode='json')
    with get_connection() as connection:
        connection.execute(
            'INSERT OR REPLACE INTO sessions(session_id, created_at, owner_id, role, payload_json) VALUES (?, ?, ?, ?, ?)',
            (result.session_id, datetime.utcnow().isoformat(), owner_id, role, dumps_payload(payload)),
        )
        connection.commit()


def get_session_persistent(session_id: str) -> Optional[PipelineResult]:
    with get_connection() as connection:
        row = connection.execute('SELECT payload_json FROM sessions WHERE session_id = ?', (session_id,)).fetchone()
    if not row:
        return None
    return PipelineResult.model_validate(loads_payload(row['payload_json']))
