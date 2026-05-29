from app.celery_app import celery_app

if __name__ == "__main__":
    celery_app.worker_main([
        "worker",
        "--pool=gevent",
        "--concurrency=20",
        "--prefetch-multiplier=1",
        "--loglevel=info",
    ])
