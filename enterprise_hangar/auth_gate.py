from __future__ import annotations

from fastapi import Header, HTTPException

from shared_kernel.settings import get_settings


async def require_admin_api_key(x_admin_api_key: str | None = Header(default=None)) -> None:
    expected = get_settings().admin_api_key
    if not expected:
        return
    if x_admin_api_key != expected:
        raise HTTPException(status_code=401, detail='Недостаточно прав для доступа к административному endpoint')
