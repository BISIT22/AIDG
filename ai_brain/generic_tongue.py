from __future__ import annotations

import httpx

from shared_kernel.settings import get_settings


class GenericOpenAiCompatibleProvider:
    async def generate_json(self, prompt: str) -> str:
        settings = get_settings()
        if not settings.generic_ai_api_key or not settings.generic_ai_base_url or not settings.generic_ai_model:
            raise ValueError('Не заданы GENERIC_AI_API_KEY / GENERIC_AI_BASE_URL / GENERIC_AI_MODEL')

        headers = {
            'Authorization': f'Bearer {settings.generic_ai_api_key}',
            'Content-Type': 'application/json',
        }
        payload = {
            'model': settings.generic_ai_model,
            'response_format': {'type': 'json_object'},
            'messages': [
                {'role': 'system', 'content': 'Ты аналитик данных и отвечаешь только JSON-объектом.'},
                {'role': 'user', 'content': prompt},
            ],
            'temperature': 0.2,
        }
        url = settings.generic_ai_base_url.rstrip('/') + '/chat/completions'
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(url, headers=headers, json=payload)
            response.raise_for_status()
        data = response.json()
        return data['choices'][0]['message']['content']
