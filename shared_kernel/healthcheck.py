from __future__ import annotations

from fastapi import APIRouter

from shared_kernel.settings import get_settings

router = APIRouter(tags=['health'])


@router.get('/health')
async def healthcheck() -> dict[str, str | int]:
    settings = get_settings()
    return {
        'status': 'ok',
        'ai_provider': settings.ai_provider,
        'max_file_size_mb': settings.max_file_size_mb,
    }
