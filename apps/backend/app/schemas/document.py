from pydantic import BaseModel


class VideoInfoResponse(BaseModel):
    platform: str
    video_id: str
    title: str
    url: str
    thumbnail_url: str
    duration: int


class DocumentResponse(BaseModel):
    id: str
    video: VideoInfoResponse
    title: str
    summary: str
    key_points: list[dict]
    timeline: list[dict]
    concepts: list[dict]
    action_items: list[dict]
    markdown_raw: str
    language: str
    model_used: str
    created_at: str
    updated_at: str


class DocumentListItemResponse(BaseModel):
    id: str
    title: str
    video: dict
    language: str
    created_at: str


class DocumentListResponse(BaseModel):
    items: list[DocumentListItemResponse]
    total: int
    page: int
    per_page: int


class DocumentUpdateRequest(BaseModel):
    summary: str | None = None
    key_points: list[dict] | None = None
    timeline: list[dict] | None = None
    concepts: list[dict] | None = None
    action_items: list[dict] | None = None


class DocumentUpdateResponse(BaseModel):
    id: str
    updated_at: str
