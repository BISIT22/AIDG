from __future__ import annotations

import httpx

from shared_kernel.settings import get_settings


class YandexProvider:
    async def generate_json(self, prompt: str) -> str:
        settings = get_settings()
        if not settings.yandex_api_key or not settings.yandex_folder_id:
            raise ValueError("Не заданы YANDEX_API_KEY или YANDEX_FOLDER_ID")

        headers = {
            "Authorization": f"Api-Key {settings.yandex_api_key}",
            "x-folder-id": settings.yandex_folder_id,
            "Content-Type": "application/json",
        }
        payload = {
            "modelUri": settings.yandex_model_uri or f"gpt://{settings.yandex_folder_id}/yandexgpt-lite/latest",
            "completionOptions": {"stream": False, "temperature": 0.2, "maxTokens": 4000},
            "messages": [
                {"role": "system", "text": "Ты аналитик данных и отвечаешь только JSON-объектом."},
                {"role": "user", "text": prompt},
            ],
        }
        async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
            response = await client.post(
                "https://llm.api.cloud.yandex.net/foundationModels/v1/completion",
                headers=headers,
                json=payload,
            )
            response.raise_for_status()
        data = response.json()
        return data["result"]["alternatives"][0]["message"]["text"]
