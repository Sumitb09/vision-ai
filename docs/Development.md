# Development

Start dependencies and hot-reload API with `docker compose -f docker-compose.dev.yml up --build`.
Run `PYTHONPATH=backend pytest backend/tests`, `ruff check backend/app backend/tests`,
and `black --check backend/app backend/tests`. Use the Celery worker service for
long-running tasks. Configuration is environment-driven; see `backend/config`.
