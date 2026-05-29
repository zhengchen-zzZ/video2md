import enum
import uuid

from sqlalchemy import DateTime, Enum, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Platform(str, enum.Enum):
    youtube = "youtube"
    bilibili = "bilibili"


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    platform: Mapped[Platform] = mapped_column(Enum(Platform), nullable=False)
    video_id: Mapped[str] = mapped_column(String(64), nullable=False)
    url: Mapped[str] = mapped_column(String(512), nullable=False)
    title: Mapped[str] = mapped_column(String(512), nullable=False, default="")
    duration: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    language: Mapped[str] = mapped_column(String(10), nullable=False, default="")
    thumbnail_url: Mapped[str] = mapped_column(String(1024), nullable=False, default="")
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())

    transcripts = relationship("Transcript", back_populates="video", uselist=True)
    documents = relationship("Document", back_populates="video", uselist=True)
    tasks = relationship("Task", back_populates="video", uselist=True)

    __table_args__ = (
        # unique constraint on platform+video_id via index
        {"sqlite_autoincrement": True},
    )
