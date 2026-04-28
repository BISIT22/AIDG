# AI Dashboard Generator — Аудит реализации

## 1. Цель документа

Этот документ фиксирует текущее состояние разработки проекта **AI Dashboard Generator**:
- что именно реализовано;
- как именно это реализовано;
- где это реализовано в кодовой базе;
- какие ограничения и технический долг остаются;
- что рекомендуется доработать в первую очередь.

Документ предназначен для:
- технического аудита;
- пресейла;
- передачи проекта другой команде;
- планирования продуктовой и инженерной дорожной карты.

---

## 2. Краткий статус проекта

Текущее состояние проекта можно охарактеризовать как:

**Основа enterprise-продукта / продвинутый прототип**

Проект уже включает:
- веб-интерфейс;
- асинхронный конвейер через модель заданий;
- AI-слой с реестром провайдеров;
- постоянное хранилище;
- JWT RBAC;
- аномалии, прогнозы, чат;
- генерацию PDF и резервный ZIP-архив;
- инфраструктурный слой, подготовленный к PostgreSQL и Redis.

При этом ещё остаются доработки до полноценного промышленного enterprise-продукта.

---

## 3. Что реализовано

## 3.1. Веб-приложение с SPA-интерфейсом

### Что реализовано
Пользователь может:
- зайти на единственную страницу приложения;
- загрузить CSV/XLS/XLSX;
- дождаться завершения job;
- увидеть превью графиков;
- увидеть аномалии и прогнозы;
- использовать чат с данными;
- скачать PDF или ZIP fallback.

### Где реализовано
- `/web_face/dashboard.html`
- `/web_face/static/uploader.js`
- `/web_face/static/preview.js`
- `/web_face/static/theme.css`
- `/web_face/page_router.py`

### Как реализовано
- фронтенд собран как SPA на Alpine.js;
- upload выполняется через fetch;
- обработка идет через polling job status;
- графики рендерятся как HTML snippets от Plotly;
- чат использует отдельный API endpoint.

---

## 3.2. Приём файла и валидация

### Что реализовано
- загрузка через `POST /api/upload`;
- проверка MIME/расширения;
- ограничение размера;
- безопасное формирование директории сессии;
- постановка в конвейер заданий.

### Где реализовано
- `/upload_station/file_receiver.py`
- `/upload_station/format_detector.py`
- `/upload_station/size_guard.py`
- `/shared_kernel/security_gate.py`

### Как реализовано
- `format_detector.py` определяет `csv | xlsx | xls`;
- `size_guard.py` отклоняет слишком большие и пустые файлы;
- `security_gate.py` создаёт безопасную директорию для конкретной сессии;
- `file_receiver.py` создаёт задание и запускает конвейер, ориентированный на worker-обработку.

---

## 3.3. Асинхронная обработка через job model

### Что реализовано
- `POST /api/upload` возвращает `job_id`;
- `GET /api/job/{job_id}` позволяет проверять статус;
- конвейер выполняется не внутри ответа upload endpoint, а в фоне.

### Где реализовано
- `/upload_station/file_receiver.py`
- `/enterprise_hangar/job_board.py`
- `/enterprise_hangar/persistent_job_store.py`
- `/enterprise_hangar/job_endpoint.py`
- `/enterprise_hangar/worker_service.py`

### Как реализовано
- upload endpoint создаёт задание;
- фоновое выполнение вызывает `run_pipeline_job(...)`;
- статус задания обновляется по этапам;
- информация о задании сохраняется и в памяти, и в постоянном хранилище.

### Ограничение
Сейчас в качестве механизма выполнения используется `BackgroundTasks`, а не настоящий распределённый брокер задач и worker-инфраструктура.

---

## 3.4. Очистка и нормализация данных

### Что реализовано
- чтение CSV/XLS/XLSX;
- fallback по кодировкам CSV;
- заполнение пропусков;
- базовая фильтрация выбросов;
- определение типов колонок;
- построение профиля датасета.

### Где реализовано
- `/cleaning_department/pipeline.py`
- `/cleaning_department/null_hunter.py`
- `/cleaning_department/type_guesser.py`
- `/cleaning_department/outlier_filter.py`

### Как реализовано
- CSV читается с попытками `utf-8`, `utf-8-sig`, `cp1251`, `latin1`;
- NaN заменяются по типу колонки;
- выбросы фильтруются через IQR-подход;
- строится `DataProfile` с head/statistics/type hints.

---

## 3.5. AI-анализ структуры данных и планирование графиков

### Что реализовано
- сборка prompt на основе структуры и head датасета;
- поддержка нескольких LLM провайдеров;
- strict JSON parsing;
- repair prompt при ошибке JSON;
- fallback plan при полном отказе AI.

### Где реализовано
- `/ai_brain/prompt_composer.py`
- `/ai_brain/response_parser.py`
- `/ai_brain/orchestrator.py`
- `/ai_brain/provider_registry.py`
- `/ai_brain/provider_contract.py`
- `/ai_brain/sdk_contracts.py`
- `/ai_brain/openai_tongue.py`
- `/ai_brain/yandex_tongue.py`
- `/ai_brain/generic_tongue.py`

### Как реализовано
- prompt строится из `DataProfile`;
- provider выбирается по `AI_PROVIDER`;
- если ответ AI невалиден — запускается repair запрос;
- если всё равно невалиден или провайдер недоступен — строится fallback `AiChartPlan`.

---

## 3.6. Подключение любой нейросети после продажи

### Что реализовано
Система умеет переключаться между:
- OpenAI;
- YandexGPT;
- generic OpenAI-compatible API.

### Где реализовано
- `/ai_brain/provider_registry.py`
- `/ai_brain/generic_tongue.py`
- `/shared_kernel/settings.py`
- `/.env.example`

### Как реализовано
Через env-конфиг:
```text
AI_PROVIDER=generic
GENERIC_AI_API_KEY=...
GENERIC_AI_BASE_URL=https://vendor.example.com/v1
GENERIC_AI_MODEL=custom-model
```

### Что это даёт
Если у заказчика есть:
- корпоративный AI gateway;
- private LLM;
- hosted OpenAI-compatible inference API;
- своя inference-прокладка;

то интеграция выполняется без переписывания pipeline.

---

## 3.7. Генерация графиков

### Что реализовано
- bar;
- line;
- pie;
- scatter;
- histogram;
- fallback по колонкам, если AI выбрал несуществующие поля;
- экспорт PNG.

### Где реализовано
- `/chart_factory/blueprint.py`
- `/chart_factory/plotly_builder.py`
- `/chart_factory/gallery.py`
- `/chart_factory/insight_writer.py`

### Как реализовано
- `ChartBlueprint` валидируется через Pydantic;
- builder строит Plotly figure;
- gallery генерирует HTML и PNG для каждого графика.

---

## 3.8. AI Radar аномалий

### Что реализовано
- поиск выбросов по числовым колонкам;
- поиск сильных корреляций;
- возврат карточек с severity.

### Где реализовано
- `/analysis_laboratory/anomaly_radar.py`

### Как реализовано
- используется IQR-подход для выбросов;
- строится матрица корреляций;
- выдаются наиболее значимые находки.

---

## 3.9. Forecast Oracle

### Что реализовано
- базовые прогнозные сигналы по числовым колонкам;
- расчет простого тренда;
- верхняя и нижняя границы.

### Где реализовано
- `/analysis_laboratory/forecast_oracle.py`

### Как реализовано
- используется rolling mean и линейный сдвиг;
- формируется компактный forecast insight.

### Ограничение
Это эвристический прогноз, а не production-grade time series model.

---

## 3.10. Chat with Data

### Что реализовано
- вопросы к данным на естественном языке;
- вычисление count / mean / min / max;
- простые графические ответы;
- история сообщений.

### Где реализовано
- `/chat_operator/query_interpreter.py`
- `/chat_operator/chat_endpoint.py`
- `/shared_kernel/chat_history_store.py`

### Как реализовано
- backend интерпретирует вопрос через эвристики;
- формирует ответ и при необходимости chart payload;
- история сохраняется в persistent store.

### Ограничение
Сейчас это не полноценный LLM-powered query planner, а безопасный heuristic chat engine.

---

## 3.11. Генерация отчёта

### Что реализовано
- HTML отклик;
- PDF генерация;
- fallback ZIP с PNG-графиками;
- каталог отчётов по сессии.

### Где реализовано
- `/report_studio/template.html`
- `/report_studio/pdf_composer.py`
- `/report_studio/download_endpoint.py`
- `/shared_kernel/report_catalog_store.py`

### Как реализовано
- Jinja2 рендерит HTML;
- WeasyPrint пытается создать PDF;
- если неудачно — собирается ZIP архив;
- артефакты регистрируются в `report_catalog`.

---

## 3.12. Persistent storage

### Что реализовано
- jobs;
- sessions;
- chat_history;
- report_catalog.

### Где реализовано
- `/shared_kernel/persistence.py`
- `/shared_kernel/persistent_session_store.py`
- `/enterprise_hangar/persistent_job_store.py`
- `/shared_kernel/chat_history_store.py`
- `/shared_kernel/report_catalog_store.py`

### Как реализовано
- по умолчанию — SQLite;
- при наличии `DATABASE_URL=postgresql://...` — PostgreSQL mode.

### Ограничение
Нет Alembic/migration system и нет ORM/async DB layer.

---

## 3.13. Авторизация и роли

### Что реализовано
- JWT bearer auth;
- RBAC;
- роли analyst/manager/admin;
- demo login endpoint;
- admin API key gate.

### Где реализовано
- `/enterprise_hangar/rbac.py`
- `/enterprise_hangar/auth_endpoint.py`
- `/enterprise_hangar/auth_gate.py`
- `/enterprise_hangar/admin_endpoint.py`

### Как реализовано
- demo endpoint выдаёт JWT;
- `require_roles(...)` ограничивает доступ;
- admin endpoints дополнительно могут защищаться заголовком `X-Admin-API-Key`.

### Ограничение
Нет полноценной user database, refresh tokens, password auth и SSO.

---

## 3.14. Redis-ready инфраструктура

### Что реализовано
- Redis-first rate limiting;
- in-memory fallback при отсутствии Redis.

### Где реализовано
- `/shared_kernel/redis_bridge.py`
- `/shared_kernel/rate_limiter.py`

### Как реализовано
- если `REDIS_URL` задан — лимиты идут через Redis key counter;
- если Redis недоступен — используется локальный memory bucket.

### Ограничение
Пока Redis не используется как полноценный queue broker и distributed cache layer.

---

## 3.15. Observability

### Что реализовано
- structured logging;
- middleware для измерения request time;
- `X-Process-Time-Ms`;
- health endpoint.

### Где реализовано
- `/shared_kernel/observability.py`
- `/shared_kernel/healthcheck.py`
- `/app.py`

### Ограничение
Нет Prometheus metrics, tracing и alerting.

---

## 4. Как это работает в целом

## 4.1. Сценарий загрузки
1. Пользователь получает demo JWT.
2. Загружает файл через `POST /api/upload`.
3. Система создаёт job.
4. Worker service обрабатывает файл.
5. Результат сохраняется как session.
6. UI poll’ит `GET /api/job/{job_id}`.
7. После completion UI подгружает данные сессии.
8. Пользователь скачивает PDF или ZIP.

## 4.2. Сценарий чата
1. Пользователь задаёт вопрос к `session_id`.
2. Backend перечитывает датасет.
3. Интерпретатор отвечает и, если нужно, строит chart payload.
4. История сохраняется в БД.

---

## 5. Что нужно доработать

## 5.1. Критически важно

### 1. Настоящий distributed worker
Сейчас используется `BackgroundTasks`, что не подходит для серьёзной нагрузки.

**Нужно сделать:**
- Celery / RQ / Dramatiq;
- отдельный worker container/process;
- broker через Redis/RabbitMQ.

### 2. Реальные миграции БД
Сейчас схема создаётся вручную через bootstrap.

**Нужно сделать:**
- Alembic;
- versioned migrations;
- schema evolution strategy.

### 3. Production auth
Сейчас есть demo login и JWT, но нет user management.

**Нужно сделать:**
- users table;
- hashed passwords или SSO/OIDC;
- refresh tokens;
- token revocation.

### 4. Object storage
Сейчас файлы и PNG/PDF хранятся на локальном диске.

**Нужно сделать:**
- S3/MinIO-compatible storage;
- signed URLs;
- retention policies.

### 5. Многоарендность
Сейчас owner/role есть, но полноценной tenant isolation нет.

**Нужно сделать:**
- tenant_id;
- разграничение данных;
- tenant-aware storage and auth.

---

## 5.2. Важно в ближайшее время

### 6. Настоящий ChatBI
Текущий чат — heuristic.

**Нужно сделать:**
- LLM query planner;
- guardrails;
- explainable query execution;
- safe dataframe/sql execution layer.

### 7. Настоящая прогнозная аналитика
Текущий forecast — базовая эвристика.

**Нужно сделать:**
- Prophet / statsmodels / ML forecasting;
- seasonality;
- confidence intervals на настоящих графиках.

### 8. Улучшенная anomaly detection
Сейчас применяются базовые статистические методы.

**Нужно сделать:**
- time-series anomaly detection;
- categorical drift;
- event detection.

### 9. Полноценный frontend cabinet
Сейчас UI функционален, но не enterprise dashboard class.

**Нужно сделать:**
- login screen;
- список job;
- список сессий;
- каталог отчётов;
- история чатов;
- управление профилем.

---

## 5.3. Среднесрочно

### 10. Метрики и мониторинг
**Нужно сделать:**
- Prometheus metrics;
- Grafana dashboards;
- alerting;
- tracing.

### 11. Тестовое покрытие
Сейчас полноценного test suite нет.

**Нужно сделать:**
- unit tests;
- integration tests;
- API contract tests;
- smoke tests.

### 12. Security hardening
**Нужно сделать:**
- secure headers;
- anti-malware scan;
- secret manager integration;
- audit logs.

---

## 6. Приоритет доработок

### Приоритет 1
- distributed worker;
- PostgreSQL migrations;
- production auth;
- object storage.

### Приоритет 2
- real ChatBI;
- real forecasting;
- enhanced anomaly engine;
- user cabinet.

### Приоритет 3
- observability stack;
- security hardening;
- multi-tenant model;
- automated testing.

---

## 7. Заключение

Проект уже реализован на сильном уровне для предпродажной демонстрации, пилота и технологической оценки. Архитектурно он уже показывает, что продукт:
- масштабируем;
- AI-agnostic;
- пригоден для enterprise customization;
- имеет понятную эволюцию к production-grade платформе.

Однако для полноценного промышленного внедрения необходим следующий этап инженерного усиления, прежде всего в части:
- distributed workers;
- полноценной инфраструктуры PostgreSQL/Redis;
- production auth;
- object storage;
- тестов и мониторинга.
