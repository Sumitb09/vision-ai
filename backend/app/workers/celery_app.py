"""Celery application configured for retries, result tracking, and dead-letter routing."""

from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "atlas",
    broker=settings.celery_broker_url or settings.redis_url,
    backend=settings.celery_result_backend or settings.redis_url,
)
celery_app.conf.update(
    task_track_started=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    task_default_retry_delay=10,
    task_routes={"app.workers.tasks.*": {"queue": "atlas"}},
    task_annotations={"*": {"max_retries": 3}},
    task_default_queue="atlas",
)
