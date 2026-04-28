from __future__ import annotations

import zipfile
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from shared_kernel.contracts import PipelineResult
from shared_kernel.report_catalog_store import append_report


def render_pdf_report(result: PipelineResult, session_dir: Path) -> tuple[Path | None, Path | None]:
    env = Environment(
        loader=FileSystemLoader("report_studio"),
        autoescape=select_autoescape(["html"]),
    )
    template = env.get_template("template.html")
    html = template.render(
        dataset_type=result.ai_plan.dataset_type,
        row_count=result.profile.row_count,
        charts=result.charts,
        anomalies=result.anomalies,
        forecasts=result.forecasts,
    )
    html_path = session_dir / "report.html"
    html_path.write_text(html, encoding="utf-8")

    pdf_path = session_dir / "dashboard_report.pdf"
    try:
        from weasyprint import HTML

        HTML(string=html, base_url=Path.cwd().as_posix()).write_pdf(str(pdf_path))
        append_report(result.session_id, 'pdf', str(pdf_path))
        return pdf_path, None
    except Exception:
        archive_path = session_dir / "charts_fallback.zip"
        with zipfile.ZipFile(archive_path, "w") as archive:
            for chart in result.charts:
                if chart.image_path and chart.image_path.exists():
                    archive.write(chart.image_path, arcname=chart.image_path.name)
        append_report(result.session_id, 'zip', str(archive_path))
        return None, archive_path
