from __future__ import annotations

import pandas as pd

from shared_kernel.contracts import ForecastInsight


def build_forecasts(dataframe: pd.DataFrame) -> list[ForecastInsight]:
    forecasts: list[ForecastInsight] = []
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)

    for column in numeric_columns[:2]:
        series = dataframe[column].dropna().reset_index(drop=True)
        if len(series) < 6:
            continue

        rolling = series.rolling(window=min(5, len(series)), min_periods=2).mean().dropna()
        slope = (rolling.iloc[-1] - rolling.iloc[0]) / max(len(rolling) - 1, 1)
        last_value = float(series.iloc[-1])
        forecast_values = [round(last_value + slope * step, 2) for step in range(1, 8)]
        spread = max(series.std(ddof=0), 1.0)
        lower_bound = [round(value - spread, 2) for value in forecast_values]
        upper_bound = [round(value + spread, 2) for value in forecast_values]
        direction = "рост" if slope >= 0 else "снижение"

        forecasts.append(
            ForecastInsight(
                column=column,
                horizon=7,
                direction=direction,
                forecast_values=forecast_values,
                lower_bound=lower_bound,
                upper_bound=upper_bound,
                summary=f"По колонке «{column}» ожидается {direction} в ближайшие 7 шагов наблюдений.",
            )
        )

    return forecasts
