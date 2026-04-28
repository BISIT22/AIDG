from shared_kernel.contracts import DataProfile


PROMPT_TEMPLATE = """Ты — аналитик данных. Тебе передана структура CSV/Excel-файла.

Вот первые 25 строк данных: {head_data}

Вот статистика по колонкам: {column_stats}

Твоя задача:
1. Определи, что это за данные (продажи, маркетинг, финансы, логистика, другое).
2. Предложи ровно 5 графиков, которые максимально осмысленно визуализируют эти данные.
3. Для каждого графика укажи:
   - Тип (bar, line, pie, scatter, histogram)
   - Колонку для оси X
   - Колонку для оси Y (если нужна)
   - Заголовок графика на русском
   - Один текстовый инсайт (1-2 предложения), который можно разместить под графиком

Ответ верни СТРОГО в JSON-формате:
{{
  \"dataset_type\": \"продажи\",
  \"charts\": [
    {{
      \"chart_type\": \"bar\",
      \"x_column\": \"месяц\",
      \"y_column\": \"выручка\",
      \"title\": \"Выручка по месяцам\",
      \"insight\": \"Пик выручки приходится на декабрь, что вероятно связано с сезонным спросом.\"
    }}
  ]
}}"""


def compose_prompt(profile: DataProfile) -> str:
    return PROMPT_TEMPLATE.format(
        head_data=profile.head_records,
        column_stats={
            "dtypes": profile.dtypes,
            "nulls": profile.nulls,
            "stats": profile.stats,
            "row_count": profile.row_count,
        },
    )


def compose_repair_prompt(raw_response: str) -> str:
    return (
        "Исправь ответ и верни только корректный JSON по требуемой схеме без markdown. "
        f"Исходный ответ: {raw_response}"
    )
