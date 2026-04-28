from pathlib import Path
from typing import Literal


def detect_format(filename: str, content_type: str) -> tuple[Literal["csv", "xlsx", "xls"], str | None]:
    suffix = Path(filename).suffix.lower()
    if suffix == ".csv" or content_type in {"text/csv", "application/csv"}:
        return "csv", "utf-8"
    if suffix == ".xlsx" or content_type == "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet":
        return "xlsx", None
    if suffix == ".xls" or content_type == "application/vnd.ms-excel":
        return "xls", None
    raise ValueError("Поддерживаются только CSV, XLSX и XLS")
