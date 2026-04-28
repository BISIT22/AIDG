from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Literal

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel

from shared_kernel.settings import get_settings

security = HTTPBearer(auto_error=False)


class AuthUser(BaseModel):
    user_id: str
    role: Literal['analyst', 'manager', 'admin']


def create_access_token(user_id: str, role: Literal['analyst', 'manager', 'admin']) -> str:
    settings = get_settings()
    payload = {
        'sub': user_id,
        'role': role,
        'exp': datetime.now(timezone.utc) + timedelta(hours=12),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm='HS256')


async def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(security)) -> AuthUser:
    settings = get_settings()
    if not credentials:
        raise HTTPException(status_code=401, detail='Требуется авторизация')
    try:
        payload = jwt.decode(credentials.credentials, settings.jwt_secret_key, algorithms=['HS256'])
        return AuthUser(user_id=payload['sub'], role=payload['role'])
    except Exception as exc:
        raise HTTPException(status_code=401, detail='Невалидный токен') from exc


def require_roles(*roles: str):
    async def _checker(user: AuthUser = Depends(get_current_user)) -> AuthUser:
        if user.role not in roles:
            raise HTTPException(status_code=403, detail='Недостаточно прав')
        return user
    return _checker
