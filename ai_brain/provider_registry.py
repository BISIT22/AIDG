from __future__ import annotations

from ai_brain.generic_tongue import GenericOpenAiCompatibleProvider
from ai_brain.openai_tongue import OpenAiProvider
from ai_brain.yandex_tongue import YandexProvider
from shared_kernel.settings import get_settings


def get_llm_provider():
    settings = get_settings()
    provider = settings.ai_provider.lower()
    if provider == 'openai':
        return OpenAiProvider()
    if provider == 'yandex':
        return YandexProvider()
    if provider == 'generic':
        return GenericOpenAiCompatibleProvider()
    raise ValueError(f'Неизвестный AI_PROVIDER: {settings.ai_provider}')
