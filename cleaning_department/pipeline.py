from __future__ import annotations

import pandas as pd

from cleaning_department.null_hunter import handle_nulls
from cleaning_department.outlier_filter import filter_outliers
from cleaning_department.type_guesser import guess_column_types
from shared_kernel.contracts import DataProfile, UploadedAsset
from shared_kernel.settings import get_settings


def _read_csv_with_fallbacks(path, encoding: str | None) -> pd.DataFrame:
    encodings = [encoding, 'utf-8', 'utf-8-sig', 'cp1251', 'latin1']
    last_error = None
    for candidate in [item for item in encodings if item]:
        try:
            return pd.read_csv(path, encoding=candidate)
        except Exception as exc:
            last_error = exc
    raise last_error or ValueError('Не удалось прочитать CSV')


async def load_and_clean_dataset(asset: UploadedAsset) -> tuple[pd.DataFrame, DataProfile]:
    try:
        if asset.detected_format == 'csv':
            dataframe = _read_csv_with_fallbacks(asset.saved_path, asset.encoding)
        else:
            dataframe = pd.read_excel(asset.saved_path)
    except Exception as exc:
        raise ValueError('Файл повреждён или имеет неверный формат') from exc

    if dataframe.empty or len(dataframe.columns) == 0:
        raise ValueError('Файл не содержит пригодных для анализа данных')

    dataframe.columns = [str(column).strip() for column in dataframe.columns]
    dataframe = handle_nulls(dataframe)
    dataframe = filter_outliers(dataframe)
    guessed_types = guess_column_types(dataframe)

    stats = {}
    described = dataframe.describe(include='all', datetime_is_numeric=True).fillna('')
    for column in described.columns:
        stats[column] = {index: str(value) for index, value in described[column].to_dict().items()}

    truncated = False
    settings = get_settings()
    if len(dataframe) > settings.chart_row_limit:
        dataframe = dataframe.head(settings.chart_row_limit).copy()
        truncated = True

    profile = DataProfile(
        column_names=[str(column) for column in dataframe.columns],
        dtypes=guessed_types,
        nulls={column: int(value) for column, value in dataframe.isna().sum().to_dict().items()},
        stats=stats,
        head_records=dataframe.head(25).astype(str).to_dict(orient='records'),
        row_count=len(dataframe),
        column_count=len(dataframe.columns),
        truncated_for_charting=truncated,
    )
    return dataframe, profile
