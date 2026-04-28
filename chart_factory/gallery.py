from __future__ import annotations

from pathlib import Path

import pandas as pd

from chart_factory.insight_writer import ensure_insight
from chart_factory.plotly_builder import build_plot
from shared_kernel.contracts import AiChartPlan, ChartBlueprint, RenderedChart


async def build_gallery(plan: AiChartPlan, dataframe: pd.DataFrame, session_dir: Path) -> list[RenderedChart]:
    chart_dir = session_dir / "charts"
    chart_dir.mkdir(parents=True, exist_ok=True)
    rendered: list[RenderedChart] = []

    for index, blueprint in enumerate(plan.charts, start=1):
        safe_blueprint = ChartBlueprint(
            chart_type=blueprint.chart_type,
            x_column=blueprint.x_column if blueprint.x_column in dataframe.columns else dataframe.columns[0],
            y_column=blueprint.y_column if not blueprint.y_column or blueprint.y_column in dataframe.columns else None,
            title=blueprint.title,
            insight=ensure_insight(blueprint),
            color_hex=blueprint.color_hex,
        )
        figure = build_plot(safe_blueprint, dataframe)
        html_snippet = figure.to_html(full_html=False, include_plotlyjs="cdn")
        image_path = chart_dir / f"chart_{index}.png"
        figure.write_image(str(image_path), format="png", width=1200, height=700, scale=2)
        rendered.append(RenderedChart(blueprint=safe_blueprint, html_snippet=html_snippet, image_path=image_path))
    return rendered
