import uuid

from celery.exceptions import SoftTimeLimitExceeded
from loguru import logger
from sqlalchemy.orm import Session

from app.celery_app import celery_app
from app.core.database import SessionLocal
from app.models import Video, Transcript, Document, Task, TaskStatus, Platform
from app.models.task import TaskStatus as TS
from app.services import subtitle as subtitle_service
from app.services import transcription as transcription_service
from app.services import llm as llm_service
from app.services import markdown as markdown_service
from app.services import dedup as dedup_service


@celery_app.task(bind=True, name="process_video")
def process_video(self, task_id: str, video_url: str):
    """Main video processing pipeline."""
    db: Session = SessionLocal()

    try:
        task = db.query(Task).filter(Task.id == task_id).first()
        if not task:
            raise ValueError(f"Task {task_id} not found")

        # Stage 1: Fetching subtitles/metadata
        _update_state(task, db, TS.fetching, 10, "Fetching subtitles")
        sub_result = subtitle_service.extract_subtitles(video_url)

        transcript_text = ""
        segments = None
        source = None
        video_info = {}

        if sub_result:
            # We have subtitles
            source = sub_result["source"]
            video_info = sub_result.get("info", {})
            sub_data = sub_result["data"]

            # Get the subtitle content URL (first entry)
            if isinstance(sub_data, list) and len(sub_data) > 0:
                sub_url = sub_data[0].get("url", "")
                if sub_url:
                    import asyncio
                    transcript_text = asyncio.get_event_loop().run_until_complete(
                        subtitle_service.download_subtitle_content(sub_url)
                    )
            segments = sub_data
        else:
            # Stage 2: Transcription fallback
            _update_state(task, db, TS.transcribing, 30, "Transcribing audio")
            result = transcription_service.transcribe_audio(video_url)
            transcript_text = result["content"]
            segments = result["segments"]
            source = "whisper_transcription"

        # Stage 3: AI processing
        _update_state(task, db, TS.processing, 60, "AI processing content")
        structured = llm_service.structure_transcript(transcript_text, segments)

        # Stage 4: Generate Markdown
        _update_state(task, db, TS.generating, 90, "Generating document")

        # Create or get Video record
        platform_info = subtitle_service.detect_platform(video_url)
        platform = platform_info[0] if platform_info else "youtube"
        vid_id = platform_info[1] if platform_info else ""

        video = db.query(Video).filter(
            Video.platform == platform,
            Video.video_id == vid_id,
        ).first()

        if not video:
            video = Video(
                platform=platform,
                video_id=vid_id,
                url=video_url,
                title=video_info.get("title", structured.get("summary", "")[:100]),
                duration=video_info.get("duration", 0),
                language=structured.get("language", ""),
                thumbnail_url=video_info.get("thumbnail", ""),
            )
            db.add(video)
            db.flush()

        # Save transcript
        transcript = Transcript(
            video_id=video.id,
            source=source,
            language=segments[0].get("lang", "") if segments and len(segments) > 0 else "",
            content=transcript_text,
            segments=segments or [],
        )
        db.add(transcript)

        # Generate markdown
        title = video.title or "Untitled Video"
        markdown_raw = markdown_service.generate_markdown(
            title=title,
            summary=structured.get("summary", ""),
            key_points=structured.get("key_points", []),
            timeline=structured.get("timeline", []),
            concepts=structured.get("concepts", []),
            action_items=structured.get("action_items", []),
        )

        # Create document
        document = Document(
            video_id=video.id,
            title=f"{title} — Structured Summary",
            summary=structured.get("summary", ""),
            key_points=structured.get("key_points", []),
            timeline=structured.get("timeline", []),
            concepts=structured.get("concepts", []),
            action_items=structured.get("action_items", []),
            markdown_raw=markdown_raw,
            language=structured.get("language", "en"),
            model_used="gpt-4o-mini",
        )
        db.add(document)
        db.flush()

        # Cache result
        dedup_service.cache_result(video_url, document.id, task_id)

        # Mark task complete
        from datetime import datetime, timezone
        task.status = TS.completed
        task.progress = 100
        task.stage_label = "Completed"
        task.completed_at = datetime.now(timezone.utc)
        db.commit()

        logger.info(f"Task {task_id} completed — document {document.id}")

    except SoftTimeLimitExceeded:
        logger.error(f"Task {task_id} exceeded soft time limit")
        _fail_task(db, task_id, "Processing timed out after 25 minutes")

    except Exception as e:
        logger.exception(f"Task {task_id} failed: {e}")
        _fail_task(db, task_id, str(e))

    finally:
        db.close()


def _update_state(task: Task, db: Session, status: TaskStatus, progress: int, label: str):
    task.status = status
    task.progress = progress
    task.stage_label = label
    db.commit()

    # Also update Celery state for SSE
    process_video.update_state(
        state="PROGRESS",
        meta={"stage": status.value, "stage_label": label, "progress": progress},
    )


def _fail_task(db: Session, task_id: str, error_message: str):
    task = db.query(Task).filter(Task.id == task_id).first()
    if task:
        task.status = TS.failed
        task.stage_label = "Failed"
        task.error_message = error_message
        db.commit()
