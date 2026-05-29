import enum
import uuid

from sqlalchemy import JSON, DateTime, Enum, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TranscriptSource(str, enum.Enum):
    manual_subtitle = "manual_subtitle"
    auto_caption = "auto_caption"
    whisper_transcription = "whisper_transcription"


class Transcript(Base):
    __tablename__ = "transcripts"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    video_id: Mapped[str] = mapped_column(String(36), ForeignKey("videos.id"), nullable=False)
    source: Mapped[TranscriptSource] = mapped_column(Enum(TranscriptSource), nullable=False)
    language: Mapped[str] = mapped_column(String(10), nullable=False, default="")
    content: Mapped[str] = mapped_column(Text, nullable=False, default="")
    segments: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())

    video = relationship("Video", back_populates="transcripts")
