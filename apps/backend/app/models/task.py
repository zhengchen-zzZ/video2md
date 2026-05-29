import enum
import uuid

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class TaskStatus(str, enum.Enum):
    pending = "pending"
    fetching = "fetching"
    transcribing = "transcribing"
    processing = "processing"
    generating = "generating"
    completed = "completed"
    failed = "failed"


class Task(Base):
    __tablename__ = "tasks"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    video_id: Mapped[str] = mapped_column(String(36), ForeignKey("videos.id"), nullable=False)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    status: Mapped[TaskStatus] = mapped_column(Enum(TaskStatus), nullable=False, default=TaskStatus.pending)
    progress: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    stage_label: Mapped[str] = mapped_column(String(128), nullable=False, default="")
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    celery_task_id: Mapped[str | None] = mapped_column(String(36), nullable=True)
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())
    completed_at: Mapped[str | None] = mapped_column(DateTime, nullable=True)

    video = relationship("Video", back_populates="tasks")
    user = relationship("User", back_populates="tasks")
