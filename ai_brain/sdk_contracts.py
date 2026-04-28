from __future__ import annotations

from typing import Protocol

from shared_kernel.contracts import AiChartPlan, ChatAnswer, DataProfile


class ChartPlanningProvider(Protocol):
    async def generate_json(self, prompt: str) -> str:
        ...


class ChatAnsweringProvider(Protocol):
    async def answer_chat(self, question: str, profile: DataProfile) -> ChatAnswer:
        ...


class InsightGenerationProvider(Protocol):
    async def generate_insight(self, prompt: str) -> str:
        ...


class AnalyticsProviderSDK(ChartPlanningProvider, ChatAnsweringProvider, InsightGenerationProvider, Protocol):
    pass
