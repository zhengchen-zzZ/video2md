from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Document, Video

router = APIRouter(tags=["videos"])


@router.get("/videos/{platform}/{video_id}")
def check_video(platform: str, video_id: str, db: Session = Depends(get_db)):
    video = db.query(Video).filter(
        Video.platform == platform,
        Video.video_id == video_id,
    ).first()

    if not video:
        return {"cached": False}

    doc = db.query(Document).filter(Document.video_id == video.id).first()
    if not doc:
        return {"cached": False}

    return {
        "cached": True,
        "document_id": doc.id,
        "title": video.title,
        "thumbnail_url": video.thumbnail_url,
    }
