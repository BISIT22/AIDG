from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from shared_kernel.settings import get_settings

try:
    import psycopg2
    import psycopg2.extras
except Exception:
    psycopg2 = None


def _db_path() -> Path:
    settings = get_settings()
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    return settings.storage_dir / 'enterprise.sqlite3'


def _is_postgres() -> bool:
    return get_settings().database_url.startswith('postgresql://') or get_settings().database_url.startswith('postgres://')


def get_connection():
    settings = get_settings()
    if _is_postgres() and psycopg2 is not None:
        connection = psycopg2.connect(settings.database_url)
        return connection
    connection = sqlite3.connect(_db_path())
    connection.row_factory = sqlite3.Row
    return connection


def bootstrap_database() -> None:
    with get_connection() as connection:
        cursor = connection.cursor()
        if _is_postgres() and psycopg2 is not None:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    session_id TEXT,
                    detail TEXT,
                    owner_id TEXT,
                    role TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    owner_id TEXT,
                    role TEXT,
                    payload_json TEXT NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id SERIAL PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS report_catalog (
                    id SERIAL PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
        else:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS jobs (
                    job_id TEXT PRIMARY KEY,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    session_id TEXT,
                    detail TEXT,
                    owner_id TEXT,
                    role TEXT
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    owner_id TEXT,
                    role TEXT,
                    payload_json TEXT NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS chat_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS report_catalog (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    file_type TEXT NOT NULL,
                    file_path TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
            ''')
        connection.commit()


def dumps_payload(payload: dict[str, Any]) -> str:
    return json.dumps(payload, ensure_ascii=False)


def loads_payload(payload_json: str) -> dict[str, Any]:
    return json.loads(payload_json)
