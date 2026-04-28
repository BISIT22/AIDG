from __future__ import annotations

from datetime import datetime

from shared_kernel.contracts import ChatMessage
from shared_kernel.persistence import get_connection


def append_chat_message(session_id: str, message: ChatMessage) -> None:
    with get_connection() as connection:
        connection.execute(
            'INSERT INTO chat_history(session_id, role, content, created_at) VALUES (?, ?, ?, ?)',
            (session_id, message.role, message.content, datetime.utcnow().isoformat()),
        )
        connection.commit()


def list_chat_history(session_id: str) -> list[ChatMessage]:
    with get_connection() as connection:
        rows = connection.execute(
            'SELECT role, content FROM chat_history WHERE session_id = ? ORDER BY id ASC',
            (session_id,),
        ).fetchall()
    return [ChatMessage(role=row['role'], content=row['content']) for row in rows]
