from __future__ import annotations

import json

from pydantic import ValidationError

from shared_kernel.contracts import AiChartPlan


def parse_ai_response(raw_response: str) -> AiChartPlan:
    try:
        payload = json.loads(raw_response)
    except json.JSONDecodeError as exc:
        raise ValueError("AI вернул некорректный JSON") from exc

    try:
        plan = AiChartPlan.model_validate(payload)
    except ValidationError as exc:
        raise ValueError("AI вернул JSON с неверной схемой") from exc

    if len(plan.charts) != 5:
        raise ValueError("AI должен вернуть ровно 5 графиков")
    return plan
