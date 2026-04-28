from shared_kernel.contracts import ChartBlueprint


def ensure_insight(blueprint: ChartBlueprint) -> str:
    return blueprint.insight.strip() or "График показывает заметную структуру в данных и может быть использован для дальнейшего анализа."
