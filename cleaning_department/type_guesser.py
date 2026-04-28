import pandas as pd


def guess_column_types(dataframe: pd.DataFrame) -> dict[str, str]:
    guessed: dict[str, str] = {}
    for column in dataframe.columns:
        series = dataframe[column]
        if pd.api.types.is_numeric_dtype(series):
            guessed[column] = "numeric"
            continue
        parsed_dates = pd.to_datetime(series, errors="coerce")
        if parsed_dates.notna().mean() > 0.7:
            guessed[column] = "datetime"
        elif series.nunique(dropna=True) <= max(12, len(series) * 0.05):
            guessed[column] = "categorical"
        else:
            guessed[column] = "text"
    return guessed
