import pandas as pd


def filter_outliers(dataframe: pd.DataFrame) -> pd.DataFrame:
    filtered = dataframe.copy()
    for column in filtered.select_dtypes(include="number").columns:
        q1 = filtered[column].quantile(0.25)
        q3 = filtered[column].quantile(0.75)
        iqr = q3 - q1
        if iqr == 0:
            continue
        lower = q1 - 1.5 * iqr
        upper = q3 + 1.5 * iqr
        filtered = filtered[(filtered[column] >= lower) & (filtered[column] <= upper)]
    return filtered.reset_index(drop=True)
