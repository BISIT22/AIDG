from __future__ import annotations

import re

import pandas as pd

from shared_kernel.contracts import ChatAnswer, ChatMessage


def answer_question(question: str, dataframe: pd.DataFrame, history: list[ChatMessage]) -> ChatAnswer:
    lowered = question.lower().strip()
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)
    all_columns = list(dataframe.columns)

    if not all_columns:
        return ChatAnswer(answer="В наборе данных нет колонок для анализа.")

    if any(word in lowered for word in ["сколько", "count", "количество", "число строк"]):
        return ChatAnswer(answer=f"В текущем наборе данных {len(dataframe)} строк.")

    target_column = next((column for column in all_columns if column.lower() in lowered), all_columns[0])
    numeric_target = next((column for column in numeric_columns if column.lower() in lowered), numeric_columns[0] if numeric_columns else None)

    if any(word in lowered for word in ["средн", "average", "mean"]):
        if not numeric_target:
            return ChatAnswer(answer="Я не нашёл числовую колонку для расчёта среднего значения.")
        value = float(dataframe[numeric_target].mean())
        return ChatAnswer(answer=f"Среднее значение по колонке «{numeric_target}» составляет {value:.2f}.")

    if any(word in lowered for word in ["максим", "max", "миним", "min"]):
        if not numeric_target:
            return ChatAnswer(answer="Для такого вопроса нужна числовая колонка, но она не найдена.")
        if any(word in lowered for word in ["миним", "min"]):
            value = float(dataframe[numeric_target].min())
            return ChatAnswer(answer=f"Минимальное значение по колонке «{numeric_target}» равно {value:.2f}.")
        value = float(dataframe[numeric_target].max())
        return ChatAnswer(answer=f"Максимальное значение по колонке «{numeric_target}» равно {value:.2f}.")

    if any(word in lowered for word in ["топ", "луч", "bar", "сравни", "сравнение"]):
        grouped = dataframe[target_column].value_counts().head(10).reset_index()
        grouped.columns = [target_column, "count"]
        return ChatAnswer(
            answer=f"Я построил сравнение по колонке «{target_column}». Наибольшая концентрация наблюдений приходится на верхние категории.",
            chart_payload={
                "chart_type": "bar",
                "x": grouped[target_column].astype(str).tolist(),
                "y": grouped["count"].tolist(),
                "title": f"Распределение по {target_column}",
            },
        )

    if any(word in lowered for word in ["динам", "trend", "график", "покажи", "line"]):
        series_column = numeric_target or numeric_columns[0] if numeric_columns else None
        if not series_column:
            return ChatAnswer(answer="Для графика динамики нужна хотя бы одна числовая колонка.")
        limited = dataframe[[series_column]].head(30).reset_index()
        return ChatAnswer(
            answer=f"Показываю динамику по колонке «{series_column}» на первых 30 наблюдениях.",
            chart_payload={
                "chart_type": "line",
                "x": limited["index"].tolist(),
                "y": limited[series_column].round(2).tolist(),
                "title": f"Динамика: {series_column}",
            },
        )

    preview_columns = ", ".join(all_columns[:5])
    return ChatAnswer(answer=f"Я вижу в данных колонки: {preview_columns}. Спросите про среднее, максимум, количество строк, топ категорий или динамику.")
