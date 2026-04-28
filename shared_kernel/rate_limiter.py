from __future__ import annotations

import time

from fastapi import HTTPException, Request

from shared_kernel.redis_bridge import get_memory_bucket, get_redis_client
from shared_kernel.settings import get_settings


async def enforce_rate_limit(request: Request) -> None:
    settings = get_settings()
    ip = request.client.host if request.client else 'unknown'
    client = get_redis_client()
    key = f'rate_limit:{ip}'

    if client:
        current = client.incr(key)
        if current == 1:
            client.expire(key, settings.rate_limit_window_seconds)
        if current > settings.rate_limit_requests:
            raise HTTPException(status_code=429, detail='Слишком много запросов, повторите позже')
        return

    now = time.time()
    window_start = now - settings.rate_limit_window_seconds
    bucket = get_memory_bucket(ip)
    while bucket and bucket[0] < window_start:
        bucket.popleft()
    if len(bucket) >= settings.rate_limit_requests:
        raise HTTPException(status_code=429, detail='Слишком много запросов, повторите позже')
    bucket.append(now)
