# Enterprise Phase 2

Доработки, которые уже учтены архитектурно:

- provider registry для быстрой подмены AI-провайдера
- admin inspection endpoints
- job board как каркас под будущую асинхронную очередь
- admin API key gate

Рекомендуемый следующий шаг:
1. заменить in-memory stores на PostgreSQL + Redis
2. вынести тяжёлый pipeline в background workers
3. добавить SSO/JWT/RBAC
4. добавить audit log и tracing
5. покрыть API integration tests
