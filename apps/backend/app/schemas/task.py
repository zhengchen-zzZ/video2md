from pydantic import BaseModel

from app.models.task import TaskStatus


class TaskCreateRequest(BaseModel):
    url: str


class TaskSubmitResponse(BaseModel):
    status: str
    task_id: str
    document_id: str | None = None


class ProgressEvent(BaseModel):
    stage: str
    stage_label: str | None = None
    progress: int | None = None
    task_id: str | None = None
    document_id: str | None = None
    error: str | None = None
    error_code: str | None = None
