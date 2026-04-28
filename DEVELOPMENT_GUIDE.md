# AI Dashboard Generator — Руководство по enterprise-разработке

## 1. Назначение системы

AI Dashboard Generator — это модульная платформа, подготовленная для enterprise-сегмента, предназначенная для автоматизации аналитики по табличным данным. Пользователь загружает CSV/XLS/XLSX-файл, после чего система выполняет управляемый конвейер обработки:

1. приём и валидация файла;
2. чтение и очистка данных;
3. AI-анализ структуры датасета;
4. генерация набора осмысленных графиков;
5. поиск аномалий и построение прогнозных сигналов;
6. генерация PDF-отчёта или резервного ZIP-архива;
7. интерактивный чат с данными;
8. сохранение истории, отчётов и метаданных.

Система спроектирована так, чтобы её можно было адаптировать под крупного корпоративного заказчика, развернуть в локальном контуре и переключать между LLM-провайдерами без переписывания бизнес-логики.

---

## 2. Архитектурные принципы

### 2.1. Доменно-ориентированная структура
В проекте отсутствуют стандартные папки вроде `src/`, `components/` или `public/`. Вместо этого структура отражает конвейер обработки данных.

### 2.2. Конвейерная модель
Каждый этап отделён логически и архитектурно. Это упрощает:
- масштабирование;
- локализацию ошибок;
- независимое тестирование;
- замену отдельных модулей;
- корпоративную кастомизацию.

### 2.3. Контрактное взаимодействие
Обмен между модулями построен на Pydantic-моделях, что даёт:
- предсказуемость структуры данных;
- валидацию на границах модулей;
- удобную сериализацию;
- совместимость с OpenAPI/FastAPI.

### 2.4. Независимый от поставщика AI подход
LLM-слой реализован через реестр провайдеров и набор SDK-контрактов. Это означает, что решение не жёстко привязано к OpenAI или YandexGPT.

---

## 3. Структура директорий

### `upload_station/`
Подсистема приёма файла.
- `file_receiver.py` — endpoint загрузки и постановка файла в очередь;
- `format_detector.py` — определение CSV/XLSX/XLS;
- `size_guard.py` — контроль размера и базовая защита.

### `cleaning_department/`
Предварительная обработка датасета.
- `null_hunter.py` — заполнение пропусков;
- `type_guesser.py` — эвристики типов колонок;
- `outlier_filter.py` — первичная фильтрация выбросов;
- `pipeline.py` — загрузка и очистка DataFrame.

### `ai_brain/`
AI-планирование визуализаций и provider SDK.
- `prompt_composer.py` — сборка промпта;
- `response_parser.py` — строгий разбор JSON;
- `provider_contract.py` — базовый контракт провайдера;
- `sdk_contracts.py` — разделённые контракты для планирования, чата и генерации инсайтов;
- `provider_registry.py` — реестр провайдеров;
- `openai_tongue.py` — провайдер OpenAI;
- `yandex_tongue.py` — провайдер Yandex;
- `generic_tongue.py` — универсальный OpenAI-compatible провайдер;
- `orchestrator.py` — оркестрация и резервный план.

### `analysis_laboratory/`
Расширенная аналитика.
- `anomaly_radar.py` — выбросы и корреляции;
- `forecast_oracle.py` — базовые прогнозные сигналы.

### `chart_factory/`
Генерация графиков.
- `blueprint.py` — модель графика;
- `plotly_builder.py` — построитель Plotly;
- `insight_writer.py` — генерация/страховка текстовых инсайтов;
- `gallery.py` — построение галереи и экспорт PNG.

### `report_studio/`
Формирование финального отчёта.
- `template.html` — HTML-шаблон отчёта;
- `pdf_composer.py` — рендер PDF и fallback ZIP;
- `download_endpoint.py` — скачивание результата.

### `chat_operator/`
Диалог с данными.
- `query_interpreter.py` — интерпретация вопроса;
- `chat_endpoint.py` — endpoint чата.

### `enterprise_hangar/`
Enterprise-инфраструктура.
- `rbac.py` — JWT и роли;
- `auth_endpoint.py` — demo login;
- `job_board.py` — in-memory слой job lifecycle;
- `persistent_job_store.py` — persistent jobs;
- `job_endpoint.py` — статус job;
- `catalog_endpoint.py` — каталог отчётов;
- `admin_endpoint.py` — административный доступ;
- `auth_gate.py` — admin API key;
- `worker_service.py` — вынос pipeline в worker-oriented слой;
- `phase2_notes.md` — заметки по развитию.

### `shared_kernel/`
Общая инфраструктура.
- `contracts.py` — все ключевые Pydantic-модели;
- `settings.py` — конфигурация;
- `observability.py` — logging;
- `healthcheck.py` — health endpoint;
- `security_gate.py` — безопасные пути;
- `session_store.py` — unified session access;
- `persistent_session_store.py` — persistent sessions;
- `chat_history_store.py` — история чатов;
- `report_catalog_store.py` — каталог отчётов;
- `persistence.py` — SQLite/PostgreSQL-ready connection abstraction;
- `rate_limiter.py` — Redis-first rate limiting;
- `redis_bridge.py` — Redis bridge и fallback.

### `web_face/`
SPA-интерфейс.
- `dashboard.html`
- `page_router.py`
- `static/uploader.js`
- `static/preview.js`
- `static/theme.css`

---

## 4. Конвейер обработки данных

### Этап 1. Загрузка
Файл принимается через `POST /api/upload`. На этом этапе:
- происходит авторизация пользователя;
- применяется ограничение частоты запросов;
- файл читается в память;
- создаётся задание;
- обработка ставится в фоновое выполнение.

### Этап 2. Очистка
Worker считывает сохранённый файл и:
- определяет корректную кодировку CSV;
- нормализует имена колонок;
- заполняет пропуски;
- фильтрует выбросы;
- строит профиль датасета.

### Этап 3. AI-анализ
Собирается промпт, который отправляется LLM-провайдеру. Ответ:
- парсится как JSON;
- валидируется через Pydantic;
- при ошибке повторно запрашивается исправленный ответ;
- при неуспехе включается резервный план.

### Этап 4. Построение графиков
На основе blueprint строятся графики Plotly. Дополнительно:
- генерируются PNG-файлы;
- добавляются блоки аномалий и прогнозов.

### Этап 5. Report
Формируется HTML, затем PDF. Если PDF не создаётся:
- создаётся ZIP с PNG-графиками.

### Этап 6. Session Persistence
Финальный результат сохраняется:
- в in-memory store;
- в persistent store;
- в report catalog.

### Этап 7. Chat
После завершения обработки пользователь может задавать вопросы к данным. История сохраняется в БД.

---

## 5. Модели данных

### 5.1. `ChartBlueprint`
Основная модель графика:
- `chart_type`
- `x_column`
- `y_column`
- `title`
- `insight`
- `color_hex`

### 5.2. `DataProfile`
Профиль очищенного датасета:
- `column_names`
- `dtypes`
- `nulls`
- `stats`
- `head_records`
- `row_count`
- `column_count`
- `truncated_for_charting`

### 5.3. `PipelineResult`
Финальный объект сессии:
- исходный файл;
- профиль данных;
- AI-план;
- графики;
- аномалии;
- прогнозы;
- путь к PDF;
- fallback archive;
- статусы этапов.

### 5.4. `UploadAcceptedResponse`
Ответ на постановку job в очередь:
- `job_id`
- `status`
- `detail`

---

## 6. API

### 6.1. Auth
#### `POST /api/auth/demo-login`
Назначение: получить JWT для demo-сценария.

Request:
```json
{
  "user_id": "demo-user",
  "role": "analyst"
}
```

Response:
```json
{
  "access_token": "...",
  "token_type": "bearer",
  "role": "analyst"
}
```

### 6.2. Upload
#### `POST /api/upload`
Назначение: постановка файла в очередь.
Требует Bearer token.

Response:
```json
{
  "job_id": "...",
  "status": "queued",
  "detail": "Файл поставлен в очередь"
}
```

### 6.3. Job Status
#### `GET /api/job/{job_id}`
Назначение: проверка статуса обработки.

### 6.4. Chat
#### `POST /api/chat/{session_id}`
Назначение: чат с данными.

### 6.5. Catalog
#### `GET /api/catalog/session/{session_id}`
Назначение: получить список сохранённых артефактов по сессии.

### 6.6. Download
#### `GET /api/download/{session_id}`
Назначение: скачать PDF или ZIP fallback.

### 6.7. Health
#### `GET /api/health`
Назначение: liveness/readiness-style check.

### 6.8. Admin
#### `GET /api/admin/session/{session_id}`
#### `GET /api/admin/job/{job_id}`
Назначение: административная инспекция.

---

## 7. Авторизация и роли

Используется JWT bearer token.

### Роли
- `analyst` — базовая аналитическая работа;
- `manager` — просмотр результатов и каталогов;
- `admin` — расширенные возможности, административный доступ.

### Текущая модель
Сейчас реализован demo-login. Для production рекомендуется:
- вынести пользователей в БД;
- добавить refresh token;
- интегрировать SSO/OIDC.

---

## 8. Хранилище данных

### 8.1. Текущая реализация
Используется абстракция `shared_kernel/persistence.py`.

Поддерживаемые режимы:
- SQLite — по умолчанию;
- PostgreSQL — при установке `DATABASE_URL=postgresql://...`.

### 8.2. Таблицы
#### `jobs`
Хранит информацию о job-пайплайне.

#### `sessions`
Хранит сериализованный `PipelineResult`.

#### `chat_history`
Хранит историю вопросов и ответов.

#### `report_catalog`
Хранит список файлов-артефактов по сессии.

---

## 9. Redis

### Текущая роль
Redis используется как optional infrastructure layer.
Если `REDIS_URL` задан:
- rate limiting идёт через Redis;
- инфраструктура готова к выносу job/cache в Redis.

Если `REDIS_URL` не задан:
- используется in-memory fallback.

### Рекомендация для production
Использовать Redis для:
- distributed rate limiting;
- job queue;
- job status cache;
- short-lived chat/session cache.

---

## 10. Worker execution model

### Сейчас
- `BackgroundTasks` запускает `run_pipeline_job(...)`
- основная логика вынесена в `enterprise_hangar/worker_service.py`

### Почему это важно
Это позволяет безболезненно перейти на:
- Celery;
- RQ;
- Dramatiq;
- собственный worker service.

### Production recommendation
Для высоконагруженной установки рекомендуется:
- web API process отдельно;
- worker process отдельно;
- Redis/RabbitMQ как broker;
- PostgreSQL как system of record.

---

## 11. AI Provider SDK

### Цели
Сделать систему независимой от одного AI-вендора.

### Реализовано
- реестр провайдеров;
- OpenAI provider;
- Yandex provider;
- Generic OpenAI-compatible provider;
- разделённые SDK-контракты.

### Пример подключения generic provider
```text
AI_PROVIDER=generic
GENERIC_AI_API_KEY=...
GENERIC_AI_BASE_URL=https://vendor.example.com/v1
GENERIC_AI_MODEL=my-model
```

### Если API не OpenAI-compatible
Нужно:
1. создать адаптер в `ai_brain/`;
2. реализовать методы SDK-контракта;
3. зарегистрировать адаптер в `provider_registry.py`.

---

## 12. Frontend

SPA построено на Alpine.js.

### Основные сценарии UI
- drag-and-drop загрузка;
- polling job status;
- отображение gallery;
- anomaly radar;
- forecast oracle;
- chat with data;
- download report.

### Ограничения текущего UI
- demo login встроен в JS;
- нет отдельного login/logout экрана;
- нет личного кабинета.

---

## 13. Обработка ошибок и fallback-стратегии

### Ошибки файла
Если файл битый или не читается:
- пользователь получает понятную ошибку.

### Ошибки AI
Если AI вернул невалидный JSON:
- выполняется repair prompt.
Если repair тоже неуспешен:
- строится fallback plan.

### Ошибки колонок
Если AI указал несуществующие колонки:
- chart builder автоматически подставляет безопасные колонки.

### Ошибки PDF
Если PDF-рендеринг падает:
- создаётся ZIP с PNG-графиками.

### Ошибки инфраструктуры
Если Redis недоступен:
- используется in-memory fallback для rate limit.
Если PostgreSQL не сконфигурирован:
- используется SQLite.

---

## 14. Конфигурация окружения

Пример ключевых переменных:
```text
OPENAI_API_KEY=
OPENAI_MODEL=gpt-4o-mini
YANDEX_API_KEY=
YANDEX_FOLDER_ID=
YANDEX_MODEL_URI=
GENERIC_AI_API_KEY=
GENERIC_AI_BASE_URL=
GENERIC_AI_MODEL=
ADMIN_API_KEY=
JWT_SECRET_KEY=change-me-in-production
DATABASE_URL=sqlite:///runtime_storage/enterprise.sqlite3
REDIS_URL=
WORKER_MODE=background_tasks
AI_PROVIDER=openai
MAX_FILE_SIZE_MB=10
SESSION_TTL_MINUTES=120
RATE_LIMIT_REQUESTS=30
RATE_LIMIT_WINDOW_SECONDS=60
CHART_ROW_LIMIT=5000
AI_TIMEOUT_SECONDS=60
```

---

## 15. Локальный запуск

### Без Docker
```powershell
pip install -r requirements.txt
uvicorn app:app --reload
```

### Docker
```powershell
docker build -t ai-dashboard-generator .
docker run --rm -p 8000:8000 --env-file .env ai-dashboard-generator
```

---

## 16. Рекомендованный production deployment

### Базовый стек
- FastAPI API container
- отдельный worker container
- PostgreSQL
- Redis
- reverse proxy (Nginx / Traefik)
- centralized logs

### Целевой pipeline
1. API принимает файл;
2. job ставится в Redis broker;
3. worker читает job;
4. worker пишет результат в PostgreSQL/object storage;
5. UI poll’ит job status;
6. пользователь получает PDF/ZIP и историю.

---

## 17. Безопасность

### Уже реализовано
- JWT auth;
- RBAC;
- admin API key;
- безопасные session directory names;
- ограничение размера файла;
- rate limiting.

### Рекомендуется добавить
- антивирусную проверку загружаемых файлов;
- шифрование секретов в secret manager;
- SSO/OIDC;
- audit trail;
- request correlation ID;
- CSP/secure headers;
- object storage с ограниченными правами доступа.

---

## 18. Наблюдаемость

### Сейчас
- structured logging;
- request timing;
- health endpoint.

### Рекомендуется добавить
- metrics endpoint;
- Prometheus;
- Grafana dashboards;
- tracing (OpenTelemetry);
- alerting.

---

## 19. План дальнейшего развития

### Высокий приоритет
1. переход на Celery/RQ/Dramatiq;
2. полноценный PostgreSQL schema migration tool;
3. настоящий user management;
4. multi-tenant isolation;
5. object storage для файлов и отчётов.

### Средний приоритет
1. расширенный ChatBI через LLM query planner;
2. real forecasting models;
3. annotation overlays on charts;
4. webhooks и scheduled reports.

### Низкий приоритет
1. white-label theming;
2. BI connectors;
3. embedding API;
4. multilingual reporting.

---

## 20. Что важно для продажи решения

### Для заказчика
Система ценна тем, что:
- экономит время аналитиков;
- ускоряет принятие решений;
- поддерживает on-premise сценарии;
- не привязана к одному AI-вендору;
- уже имеет enterprise-friendly архитектурную основу.

### Для интегратора
Проект удобен тем, что:
- модули разделены по бизнес-этапам;
- легко встраивать новые AI-провайдеры;
- можно постепенно усиливать инфраструктуру без переписывания доменной логики.

---

## 21. Итого

AI Dashboard Generator в текущем виде — это enterprise-oriented foundation для платформы автоматической аналитики. Система уже умеет:
- принимать и анализировать табличные данные;
- работать через async jobs;
- хранить историю и артефакты;
- применять RBAC;
- переключаться между AI-провайдерами;
- эволюционно переходить к PostgreSQL + Redis + dedicated workers.

Это делает её пригодной не только для MVP, но и как основу для корпоративного продукта.
