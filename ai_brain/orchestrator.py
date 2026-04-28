from shared_kernel.contracts import AiChartPlan, ChartBlueprint, DataProfile

from ai_brain.prompt_composer import compose_prompt, compose_repair_prompt
from ai_brain.provider_registry import get_llm_provider
from ai_brain.response_parser import parse_ai_response


def _fallback_plan(profile: DataProfile) -> AiChartPlan:
    columns = profile.column_names
    numeric_columns = [name for name, kind in profile.dtypes.items() if kind == 'numeric']
    base_x = columns[0]
    base_y = numeric_columns[0] if numeric_columns else None
    chart_types = ['bar', 'line', 'pie', 'histogram', 'scatter']
    charts = []
    for index, chart_type in enumerate(chart_types, start=1):
        charts.append(
            ChartBlueprint(
                chart_type=chart_type,
                x_column=base_x,
                y_column=base_y,
                title=f'Авто-график {index}: {base_x}' if not base_y else f'Авто-график {index}: {base_x} vs {base_y}',
                insight='График построен по fallback-логике, потому что AI-ответ был недоступен или некорректен.',
            )
        )
    return AiChartPlan(dataset_type='другое', charts=charts)


async def generate_chart_plan(profile: DataProfile) -> AiChartPlan:
    prompt = compose_prompt(profile)
    provider = get_llm_provider()
    try:
        raw = await provider.generate_json(prompt)
        try:
            return parse_ai_response(raw)
        except ValueError:
            repaired = await provider.generate_json(compose_repair_prompt(raw))
            return parse_ai_response(repaired)
    except Exception:
        return _fallback_plan(profile)
