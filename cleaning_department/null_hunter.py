import pandas as pd


def handle_nulls(dataframe: pd.DataFrame) -> pd.DataFrame:
    cleaned = dataframe.copy()
    for column in cleaned.columns:
        if cleaned[column].isna().all():
            cleaned[column] = cleaned[column].fillna("Нет данных")
            continue
        if pd.api.types.is_numeric_dtype(cleaned[column]):
            cleaned[column] = cleaned[column].fillna(cleaned[column].median())
        else:
            cleaned[column] = cleaned[column].fillna("Не указано")
    return cleaned
