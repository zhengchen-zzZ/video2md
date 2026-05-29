from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import Document, Video
from app.schemas.document import (
    DocumentResponse,
    VideoInfoResponse,
    DocumentListResponse,
    DocumentListItemResponse,
    DocumentUpdateRequest,
    DocumentUpdateResponse,
)

router = APIRouter(tags=["documents"])


@router.get("/documents/{document_id}", response_model=DocumentResponse)
def get_document(document_id: str, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail={"error": "not_found", "message": "Document not found"})

    video = db.query(Video).filter(Video.id == doc.video_id).first()
    video_info = VideoInfoResponse(
        platform=video.platform.value if video else "",
        video_id=video.video_id if video else "",
        title=video.title if video else "",
        url=video.url if video else "",
        thumbnail_url=video.thumbnail_url if video else "",
        duration=video.duration if video else 0,
    )

    return DocumentResponse(
        id=doc.id,
        video=video_info,
        title=doc.title,
        summary=doc.summary,
        key_points=doc.key_points,
        timeline=doc.timeline,
        concepts=doc.concepts,
        action_items=doc.action_items,
        markdown_raw=doc.markdown_raw,
        language=doc.language,
        model_used=doc.model_used,
        created_at=str(doc.created_at),
        updated_at=str(doc.updated_at),
    )


@router.get("/documents", response_model=DocumentListResponse)
def list_documents(
    page: int = 1,
    per_page: int = 20,
    search: str = "",
    db: Session = Depends(get_db),
):
    query = db.query(Document)

    if search:
        query = query.filter(Document.title.ilike(f"%{search}%"))

    total = query.count()
    items = (
        query.order_by(Document.created_at.desc())
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    result_items = []
    for doc in items:
        video = db.query(Video).filter(Video.id == doc.video_id).first()
        result_items.append(DocumentListItemResponse(
            id=doc.id,
            title=doc.title,
            video={"platform": video.platform.value if video else "", "thumbnail_url": video.thumbnail_url if video else ""},
            language=doc.language,
            created_at=str(doc.created_at),
        ))

    return DocumentListResponse(
        items=result_items,
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/documents/{document_id}/export")
def export_document(document_id: str, db: Session = Depends(get_db)):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail={"error": "not_found", "message": "Document not found"})

    from starlette.responses import Response
    import re

    safe_title = re.sub(r"[^\w\s-]", "", doc.title).strip().replace(" ", "-")[:80]
    return Response(
        content=doc.markdown_raw,
        media_type="text/markdown; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{safe_title}.md"'},
    )


@router.put("/documents/{document_id}", response_model=DocumentUpdateResponse)
def update_document(
    document_id: str,
    req: DocumentUpdateRequest,
    db: Session = Depends(get_db),
):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail={"error": "not_found", "message": "Document not found"})

    update_data = req.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(doc, field, value)

    db.commit()
    db.refresh(doc)

    return DocumentUpdateResponse(id=doc.id, updated_at=str(doc.updated_at))
