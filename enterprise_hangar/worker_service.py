from __future__ import annotations

import asyncio
from pathlib import Path

from ai_brain.orchestrator import generate_chart_plan
from analysis_laboratory.anomaly_radar import detect_anomalies
from analysis_laboratory.forecast_oracle import build_forecasts
from chart_factory.gallery import build_gallery
from cleaning_department.pipeline import load_and_clean_dataset
from enterprise_hangar.job_board import update_job
from report_studio.pdf_composer import render_pdf_report
from shared_kernel.contracts import PipelineResult, PipelineStage, UploadedAsset
from shared_kernel.observability import get_logger
from shared_kernel.security_gate import build_safe_session_dir
from shared_kernel.session_store import save_session
from shared_kernel.settings import get_settings
from upload_station.format_detector import detect_format
from upload_station.size_guard import enforce_size_guard

logger = get_logger(__name__)


def initial_stages() -> list[PipelineStage]:
    return [
        PipelineStage(key='upload', label='Загрузка'),
        PipelineStage(key='cleaning', label='Очистка'),
        PipelineStage(key='ai', label='Анализ AI'),
        PipelineStage(key='chart', label='Построение'),
        PipelineStage(key='report', label='Отчёт'),
        PipelineStage(key='view', label='Просмотр'),
    ]


def mark(stages: list[PipelineStage], key: str, status: str, message: str) -> None:
    for stage in stages:
        if stage.key == key:
            stage.status = status
            stage.message = message
            return


async def run_pipeline_job(job_id: str, file_name: str, content_type: str, content: bytes, owner_id: str, role: str) -> None:
    stages = initial_stages()
    try:
        await enforce_size_guard(len(content))
        detected_format, encoding = detect_format(file_name or 'dataset', content_type or '')
        mark(stages, 'upload', 'done', 'Файл принят')
        update_job(job_id, status='processing', detail='Файл принят, стартовал pipeline')

        settings = get_settings()
        session_dir = build_safe_session_dir(settings.storage_dir, file_name or 'dataset')
        saved_path = session_dir / (file_name or f'dataset.{detected_format}')
        saved_path.write_bytes(content)
        asset = UploadedAsset(
            original_name=file_name or saved_path.name,
            saved_path=saved_path,
            detected_format=detected_format,
            encoding=encoding,
            size_bytes=len(content),
        )

        mark(stages, 'cleaning', 'active', 'Очистка данных')
        dataframe, profile = await load_and_clean_dataset(asset)
        mark(stages, 'cleaning', 'done', 'Данные очищены')
        update_job(job_id, status='processing', detail='Очистка завершена')

        mark(stages, 'ai', 'active', 'Запрос к AI')
        ai_plan = await generate_chart_plan(profile)
        mark(stages, 'ai', 'done', 'План графиков получен')
        update_job(job_id, status='processing', detail='AI-анализ завершён')

        mark(stages, 'chart', 'active', 'Строим графики')
        charts = await build_gallery(ai_plan, dataframe, session_dir)
        anomalies = detect_anomalies(dataframe)
        forecasts = build_forecasts(dataframe)
        mark(stages, 'chart', 'done', 'Графики, аномалии и прогнозы готовы')

        partial = PipelineResult(
            uploaded_asset=asset,
            profile=profile,
            ai_plan=ai_plan,
            charts=charts,
            anomalies=anomalies,
            forecasts=forecasts,
            stages=stages,
        )

        mark(stages, 'report', 'active', 'Генерируем PDF')
        pdf_path, archive_path = render_pdf_report(partial, session_dir)
        partial.pdf_path = pdf_path
        partial.fallback_archive_path = archive_path
        mark(stages, 'report', 'done', 'PDF готов' if pdf_path else 'PDF недоступен, подготовлен архив PNG')
        mark(stages, 'view', 'done', 'Превью доступно')

        save_session(partial, owner_id=owner_id, role=role)
        update_job(job_id, status='completed', session_id=partial.session_id, detail='Pipeline завершён успешно')
        logger.info('Worker completed | job_id=%s | session_id=%s', job_id, partial.session_id)
    except Exception as exc:
        failed_stage = next((stage for stage in stages if stage.status == 'active'), stages[0])
        mark(stages, failed_stage.key, 'failed', str(exc))
        update_job(job_id, status='failed', detail=str(exc))
        logger.exception('Worker failed | job_id=%s | stage=%s | reason=%s', job_id, failed_stage.key, exc)


if __name__ == '__main__':
    asyncio.run(asyncio.sleep(0))
    print('Worker service module is ready. Integrate with Redis/Celery/RQ in production.')
