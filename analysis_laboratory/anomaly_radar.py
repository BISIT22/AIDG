from __future__ import annotations

import math
from typing import Any

import pandas as pd

from shared_kernel.contracts import AnomalyInsight


def detect_anomalies(dataframe: pd.DataFrame) -> list[AnomalyInsight]:
    findings: list[AnomalyInsight] = []
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)

    for column in numeric_columns:
        series = dataframe[column].dropna()
        if len(series) < 4:
            continue

        q1 = series.quantile(0.25)
        q3 = series.quantile(0.75)
        iqr = q3 - q1
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        outliers = series[(series < lower) | (series > upper)]

        for idx, value in outliers.head(3).items():
            baseline = series.median() if not math.isclose(series.median(), 0.0) else 1.0
            deviation = abs((value - baseline) / baseline)
            findings.append(
                AnomalyInsight(
                    kind="outlier",
                    column=column,
                    title=f"Аномалия в колонке «{column}»",
                    description=f"Значение {value:.2f} заметно выбивается из типичного диапазона по колонке «{column}».",
                    severity=min(1.0, round(float(deviation), 2)),
                    point_index=str(idx),
                    point_value=float(value),
                )
            )

    correlation_candidates = []
    if len(numeric_columns) >= 2:
        corr = dataframe[numeric_columns].corr(numeric_only=True)
        seen: set[tuple[str, str]] = set()
        for left in numeric_columns:
            for right in numeric_columns:
                if left == right or (right, left) in seen:
                    continue
                seen.add((left, right))
                value = corr.loc[left, right]
                if pd.notna(value) and abs(value) >= 0.7:
                    correlation_candidates.append(
                        AnomalyInsight(
                            kind="correlation",
                            column=f"{left} ↔ {right}",
                            title="Сильная корреляция между показателями",
                            description=f"Колонки «{left}» и «{right}» движутся синхронно (коэффициент {value:.2f}). Это хороший кандидат для причинно-следственного анализа.",
                            severity=round(abs(float(value)), 2),
                        )
                    )

    findings.extend(correlation_candidates[:2])
    findings.sort(key=lambda item: item.severity, reverse=True)
    return findings[:6]
