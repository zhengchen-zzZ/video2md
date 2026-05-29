import hashlib

import redis
from loguru import logger

from app.core.config import settings


def _get_redis() -> redis.Redis:
    return redis.from_url(settings.REDIS_URL)


def video_url_hash(url: str) -> str:
    """Generate a deterministic hash for a video URL."""
    return hashlib.sha256(url.encode()).hexdigest()[:16]


def check_duplicate(url: str) -> dict | None:
    """Check if video was already processed. Returns status dict or None."""
    r = _get_redis()
    h = video_url_hash(url)

    # Check result cache (7-day TTL)
    result_key = f"video_result:{h}"
    cached = r.get(result_key)
    if cached:
        logger.info(f"Cache hit for {url}")
        import json
        return {"status": "cached", **json.loads(cached)}

    # Check if job is in progress (24h TTL)
    job_key = f"video_job:{h}"
    job_data = r.get(job_key)
    if job_data:
        logger.info(f"Job in progress for {url}")
        import json
        return {"status": "processing", **json.loads(job_data)}

    return None


def mark_job_started(url: str, task_id: str) -> bool:
    """Atomically mark job as started. Returns False if already in progress."""
    r = _get_redis()
    h = video_url_hash(url)
    job_key = f"video_job:{h}"

    import json
    acquired = r.set(job_key, json.dumps({"task_id": task_id}), nx=True, ex=86400)
    return acquired is not None


def cache_result(url: str, document_id: str, task_id: str) -> None:
    """Cache completed result with 7-day TTL."""
    r = _get_redis()
    h = video_url_hash(url)
    result_key = f"video_result:{h}"

    import json
    r.set(result_key, json.dumps({"document_id": document_id, "task_id": task_id}), ex=604800)
    logger.info(f"Cached result for {url}")
