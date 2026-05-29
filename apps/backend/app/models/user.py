import uuid

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String(256), unique=True, nullable=False)
    name: Mapped[str] = mapped_column(String(128), nullable=False, default="")
    avatar_url: Mapped[str] = mapped_column(String(1024), nullable=False, default="")
    provider: Mapped[str] = mapped_column(String(64), nullable=False, default="")
    provider_id: Mapped[str] = mapped_column(String(256), nullable=False, default="")
    created_at: Mapped[str] = mapped_column(DateTime, server_default=func.now())

    documents = relationship("Document", back_populates="user", uselist=True)
    tasks = relationship("Task", back_populates="user", uselist=True)
