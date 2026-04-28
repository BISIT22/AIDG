from __future__ import annotations

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from enterprise_hangar.rbac import create_access_token

router = APIRouter(tags=['auth'])


class LoginRequest(BaseModel):
    user_id: str
    role: Literal['analyst', 'manager', 'admin']


@router.post('/auth/demo-login')
async def demo_login(payload: LoginRequest):
    return {
        'access_token': create_access_token(payload.user_id, payload.role),
        'token_type': 'bearer',
        'role': payload.role,
    }
