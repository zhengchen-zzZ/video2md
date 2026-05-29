import re
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from starlette.responses import StreamingResponse

from app.core.database import get_db
from app.models import Task, TaskStatus
from app.schemas.task import TaskCreateRequest, TaskSubmitResponse
from app.services import dedup as dedup_service
from app.services import subtitle as subtitle_service

router = APIRouter(tags=["tasks"])

URL_PATTERNS = [
    re.compile(r"(?:https?://)?(?:www\.)?youtube\.com/watch\?v=[a-zA-Z0-9_-]{11}"),
    re.compile(r"(?:https?://)?(?:www\.)?youtu\.be/[a-zA-Z0-9_-]{11}"),
    re.compile(r"(?:https?://)?(?:www\.)?bilibili\.com/video/BV[a-zA-Z0-9]+"),
]


def validate_url(url: str) -> bool:
    return any(p.match(url) for p in URL_PATTERNS)


@router.post("/tasks", response_model=TaskSubmitResponse)
def create_task(req: TaskCreateRequest, db: Session = Depends(get_db)):
    if not validate_url(req.url):
        raise HTTPException(status_code=400, detail={
            "error": "invalid_url",
            "message": "Unsupported video URL. Supported platforms: YouTube, Bilibili.",
        })

    # Check dedup
    cached = dedup_service.check_duplicate(req.url)
    if cached:
        return TaskSubmitResponse(
            status=cached["status"],
            task_id=cached.get("task_id", ""),
            document_id=cached.get("document_id"),
        )

    # Create task record
    task_id = str(uuid.uuid4())
    platform_info = subtitle_service.detect_platform(req.url)

    task = Task(
        id=task_id,
        video_id="",  # Will be populated by Celery task
        status=TaskStatus.pending,
        progress=0,
        stage_label="Queued",
    )
    db.add(task)

    # Create video stub
    from app.models import Video, Platform
    if platform_info:
        video = db.query(Video).filter(
            Video.platform == platform_info[0],
            Video.video_id == platform_info[1],
        ).first()
        if not video:
            video = Video(
                platform=platform_info[0],
                video_id=platform_info[1],
                url=req.url,
            )
            db.add(video)
            db.flush()
        task.video_id = video.id

    db.commit()

    # Queue Celery task
    from app.tasks.process_video import process_video
    celery_result = process_video.delay(task_id, req.url)
    task.celery_task_id = celery_result.id
    db.commit()

    # Mark job started
    dedup_service.mark_job_started(req.url, task_id)

    return TaskSubmitResponse(status="queued", task_id=task_id)


@router.get("/tasks/{task_id}/progress")
def stream_progress(task_id: str, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail={"error": "not_found", "message": "Task not found"})

    def event_stream():
        import json
        import time
        from app.core.database import SessionLocal

        last_progress = -1
        while True:
            local_db = SessionLocal()
            try:
                t = local_db.query(Task).filter(Task.id == task_id).first()
                if not t:
                    yield f"data: {json.dumps({'stage': 'error', 'error': 'Task not found'})}\n\n"
                    break

                if t.progress != last_progress or t.status in (TaskStatus.completed, TaskStatus.failed):
                    last_progress = t.progress
                    event = {
                        "stage": t.status.value,
                        "stage_label": t.stage_label,
                        "progress": t.progress,
                    }

                    if t.status == TaskStatus.completed:
                        doc = local_db.query(Document).filter(Document.video_id == t.video_id).first()
                        if doc:
                            event["stage"] = "done"
                            event["task_id"] = t.id
                            event["document_id"] = doc.id
                        yield f"data: {json.dumps(event)}\n\n"
                        break

                    if t.status == TaskStatus.failed:
                        event["stage"] = "error"
                        event["error"] = t.error_message or "Processing failed"
                        event["error_code"] = "processing_failed"
                        yield f"data: {json.dumps(event)}\n\n"
                        break

                    yield f"data: {json.dumps(event)}\n\n"
            finally:
                local_db.close()

            time.sleep(1)

    return StreamingResponse(event_stream(), media_type="text/event-stream")


# Import needed in the closure above
from app.models import Document
