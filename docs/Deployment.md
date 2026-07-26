# Deployment

Copy `backend/config/production.env.example` to a secret-managed `.env`, set all
credentials, then run `docker compose -f docker-compose.prod.yml up -d --build`.
Run Alembic migrations before accepting traffic. Enable the GPU worker with
`--profile gpu` on hosts with NVIDIA Container Toolkit.

Nginx exposes the API; Prometheus scrapes `/metrics`; Grafana is provisioned with
the Prometheus datasource. Probe `/health/live` for process liveness and
`/health/ready` for database, Redis, disk, memory, and GPU readiness.
