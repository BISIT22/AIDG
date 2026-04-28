from time import perf_counter

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from upload_station.file_receiver import router as upload_router
from report_studio.download_endpoint import router as report_router
from chat_operator.chat_endpoint import router as chat_router
from enterprise_hangar.admin_endpoint import router as admin_router
from enterprise_hangar.auth_endpoint import router as auth_router
from enterprise_hangar.catalog_endpoint import router as catalog_router
from enterprise_hangar.job_endpoint import router as job_router
from shared_kernel.healthcheck import router as health_router
from shared_kernel.observability import configure_logging, get_logger
from shared_kernel.persistence import bootstrap_database
from web_face.page_router import router as page_router

configure_logging()
bootstrap_database()
logger = get_logger(__name__)
app = FastAPI(title="AI Dashboard Generator", version="2.1.0-enterprise")


@app.middleware('http')
async def request_logging_middleware(request: Request, call_next):
    started = perf_counter()
    response = await call_next(request)
    duration_ms = round((perf_counter() - started) * 1000, 2)
    logger.info('HTTP %s %s -> %s in %sms', request.method, request.url.path, response.status_code, duration_ms)
    response.headers['X-Process-Time-Ms'] = str(duration_ms)
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception('Unhandled error on %s: %s', request.url.path, exc)
    return JSONResponse(status_code=500, content={'detail': 'Внутренняя ошибка сервиса'})


app.include_router(page_router)
app.include_router(upload_router, prefix="/api")
app.include_router(report_router, prefix="/api")
app.include_router(chat_router, prefix="/api")
app.include_router(auth_router, prefix="/api")
app.include_router(job_router, prefix="/api")
app.include_router(catalog_router, prefix="/api")
app.include_router(admin_router, prefix="/api")
app.include_router(health_router, prefix="/api")
app.mount("/web_face/static", StaticFiles(directory="web_face/static"), name="static")
