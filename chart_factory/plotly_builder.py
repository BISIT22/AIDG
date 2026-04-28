from __future__ import annotations

import pandas as pd
import plotly.express as px

from shared_kernel.contracts import ChartBlueprint


def build_plot(blueprint: ChartBlueprint, dataframe: pd.DataFrame):
    x_column = blueprint.x_column if blueprint.x_column in dataframe.columns else dataframe.columns[0]
    y_column = blueprint.y_column if blueprint.y_column in dataframe.columns else None
    numeric_columns = list(dataframe.select_dtypes(include="number").columns)
    fallback_numeric = numeric_columns[0] if numeric_columns else None

    if blueprint.chart_type == "bar":
        effective_y = y_column or fallback_numeric
        figure = px.bar(dataframe, x=x_column, y=effective_y, title=blueprint.title, color_discrete_sequence=[blueprint.color_hex])
    elif blueprint.chart_type == "line":
        effective_y = y_column or fallback_numeric
        figure = px.line(dataframe, x=x_column, y=effective_y, title=blueprint.title)
    elif blueprint.chart_type == "pie":
        if fallback_numeric:
            figure = px.pie(dataframe, names=x_column, values=y_column or fallback_numeric, title=blueprint.title, color_discrete_sequence=px.colors.sequential.Blues)
        else:
            figure = px.pie(dataframe[x_column].value_counts().reset_index(), names="index", values=x_column, title=blueprint.title, color_discrete_sequence=px.colors.sequential.Blues)
    elif blueprint.chart_type == "scatter":
        if len(numeric_columns) >= 2:
            effective_x = x_column if x_column in numeric_columns else numeric_columns[0]
            effective_y = y_column or numeric_columns[1]
            figure = px.scatter(dataframe, x=effective_x, y=effective_y, title=blueprint.title, color_discrete_sequence=[blueprint.color_hex])
        elif fallback_numeric:
            figure = px.scatter(dataframe.reset_index(), x="index", y=fallback_numeric, title=blueprint.title, color_discrete_sequence=[blueprint.color_hex])
        else:
            figure = px.histogram(dataframe, x=x_column, title=blueprint.title, color_discrete_sequence=[blueprint.color_hex])
    else:
        target = x_column if pd.api.types.is_numeric_dtype(dataframe[x_column]) else fallback_numeric or x_column
        figure = px.histogram(dataframe, x=target, title=blueprint.title, color_discrete_sequence=[blueprint.color_hex])

    figure.update_layout(template="plotly_white", margin=dict(l=20, r=20, t=60, b=20))
    return figure
