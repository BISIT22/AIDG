from __future__ import annotations

from typing import Protocol


class LlmProvider(Protocol):
    async def generate_json(self, prompt: str) -> str:
        ...
