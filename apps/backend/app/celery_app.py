from celery import Celery

from app.core.config import settings

celery_app = Celery(
    "video2md",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_time_limit=1800,
    task_soft_time_limit=1500,
    visibility_timeout=2400,
    task_acks_late=True,
    prefetch_multiplier=1,
    task_default_queue="video_processing",
)

celery_app.autodiscover_tasks(["app.tasks"])
