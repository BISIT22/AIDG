from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any, Literal, Optional
from uuid import uuid4

from pydantic import BaseModel, Field


class PipelineStage(BaseModel):
    key: Literal["upload", "cleaning", "ai", "chart", "report", "view"]
    label: str
    status: Literal["pending", "active", "done", "failed"] = "pending"
    message: str = ""


class UploadedAsset(BaseModel):
    file_id: str = Field(default_factory=lambda: uuid4().hex)
    original_name: str
    saved_path: Path
    detected_format: Literal["csv", "xlsx", "xls"]
    encoding: Optional[str] = None
    size_bytes: int


class DataProfile(BaseModel):
    column_names: list[str]
    dtypes: dict[str, str]
    nulls: dict[str, int]
    stats: dict[str, Any]
    head_records: list[dict[str, Any]]
    row_count: int
    column_count: int
    truncated_for_charting: bool = False


class ChartBlueprint(BaseModel):
    chart_type: Literal["bar", "line", "pie", "scatter", "histogram"]
    x_column: str
    y_column: Optional[str] = None
    title: str
    insight: str
    color_hex: str = "#2563EB"


class AiChartPlan(BaseModel):
    dataset_type: str
    charts: list[ChartBlueprint]


class RenderedChart(BaseModel):
    blueprint: ChartBlueprint
    html_snippet: str
    image_path: Optional[Path] = None


class AnomalyInsight(BaseModel):
    kind: Literal["outlier", "correlation", "trend"]
    column: str
    title: str
    description: str
    severity: float
    point_index: Optional[str] = None
    point_value: Optional[float] = None


class ForecastInsight(BaseModel):
    column: str
    horizon: int
    direction: str
    forecast_values: list[float]
    lower_bound: list[float]
    upper_bound: list[float]
    summary: str


class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class ChatRequest(BaseModel):
    question: str
    history: list[ChatMessage] = Field(default_factory=list)


class ChatAnswer(BaseModel):
    answer: str
    chart_payload: Optional[dict[str, Any]] = None


class ChatResponse(BaseModel):
    answer: str
    chart_payload: Optional[dict[str, Any]] = None
    history: list[ChatMessage]


class UploadResponse(BaseModel):
    session_id: str
    stages: list[PipelineStage]
    charts: list[RenderedChart]
    anomalies: list[AnomalyInsight]
    forecasts: list[ForecastInsight]
    profile: DataProfile


class UploadAcceptedResponse(BaseModel):
    job_id: str
    status: str
    detail: str


class PipelineResult(BaseModel):
    session_id: str = Field(default_factory=lambda: uuid4().hex)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    uploaded_asset: UploadedAsset
    profile: DataProfile
    ai_plan: AiChartPlan
    charts: list[RenderedChart]
    anomalies: list[AnomalyInsight] = Field(default_factory=list)
    forecasts: list[ForecastInsight] = Field(default_factory=list)
    pdf_path: Optional[Path] = None
    fallback_archive_path: Optional[Path] = None
    stages: list[PipelineStage]
