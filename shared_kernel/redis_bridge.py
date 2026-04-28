from __future__ import annotations

import json
from collections import defaultdict, deque

from shared_kernel.settings import get_settings

try:
    import redis
except Exception:
    redis = None


_MEMORY_BUCKETS: dict[str, deque[float]] = defaultdict(deque)


def get_redis_client():
    settings = get_settings()
    if not settings.redis_url or redis is None:
        return None
    return redis.Redis.from_url(settings.redis_url, decode_responses=True)


def get_memory_bucket(key: str) -> deque[float]:
    return _MEMORY_BUCKETS[key]


def set_json(key: str, payload: dict, ttl_seconds: int | None = None) -> None:
    client = get_redis_client()
    if client:
        client.set(key, json.dumps(payload, ensure_ascii=False), ex=ttl_seconds)


def get_json(key: str) -> dict | None:
    client = get_redis_client()
    if not client:
        return None
    raw = client.get(key)
    return json.loads(raw) if raw else None
