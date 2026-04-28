from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional

from shared_kernel.contracts import PipelineResult
from shared_kernel.persistent_session_store import get_session_persistent, save_session_persistent
from shared_kernel.settings import get_settings


_SESSION_STORE: dict[str, PipelineResult] = {}


def cleanup_expired_sessions() -> None:
    ttl = timedelta(minutes=get_settings().session_ttl_minutes)
    now = datetime.utcnow()
    expired = [session_id for session_id, result in _SESSION_STORE.items() if now - result.created_at > ttl]
    for session_id in expired:
        del _SESSION_STORE[session_id]


def save_session(result: PipelineResult, owner_id: str | None = None, role: str | None = None) -> None:
    cleanup_expired_sessions()
    _SESSION_STORE[result.session_id] = result
    save_session_persistent(result, owner_id=owner_id, role=role)


def get_session(session_id: str) -> Optional[PipelineResult]:
    cleanup_expired_sessions()
    memory_hit = _SESSION_STORE.get(session_id)
    return memory_hit or get_session_persistent(session_id)
