# API Contracts: video2md Core

**Feature**: 001-video2md-core
**Date**: 2026-05-29
**Base URL**: `/api/v1`

## Endpoints

### POST /api/v1/tasks

Submit a video for conversion.

**Request**:
```json
{
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

**Response** (200 — cached result exists):
```json
{
  "status": "cached",
  "task_id": "uuid",
  "document_id": "uuid"
}
```

**Response** (202 — new task queued):
```json
{
  "status": "queued",
  "task_id": "uuid"
}
```

**Response** (202 — task already in progress):
```json
{
  "status": "processing",
  "task_id": "uuid"
}
```

**Error** (400 — invalid URL):
```json
{
  "error": "invalid_url",
  "message": "Unsupported video URL. Supported platforms: YouTube, Bilibili."
}
```

---

### GET /api/v1/tasks/{task_id}/progress

SSE endpoint for real-time progress tracking.

**Event stream format**:
```
data: {"stage": "fetching", "stage_label": "Fetching subtitles", "progress": 10}

data: {"stage": "transcribing", "stage_label": "Transcribing audio", "progress": 30}

data: {"stage": "processing", "stage_label": "AI processing content", "progress": 60}

data: {"stage": "generating", "stage_label": "Generating document", "progress": 90}

data: {"stage": "done", "task_id": "uuid", "document_id": "uuid"}
```

**Error event**:
```
data: {"stage": "error", "error": "No speech detected in video", "error_code": "no_speech"}
```

---

### GET /api/v1/documents/{document_id}

Retrieve a generated document.

**Response** (200):
```json
{
  "id": "uuid",
  "video": {
    "platform": "youtube",
    "video_id": "dQw4w9WgXcQ",
    "title": "Video Title",
    "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
    "thumbnail_url": "https://...",
    "duration": 3600
  },
  "title": "Video Title — Structured Summary",
  "summary": "A concise 200-500 character summary...",
  "key_points": [
    {"point": "Main argument", "detail": "Supporting detail"},
    {"point": "Second argument", "detail": "Supporting detail"}
  ],
  "timeline": [
    {"timestamp": 30, "title": "Introduction", "detail": "Speaker introduces the topic"},
    {"timestamp": 180, "title": "Core Concept", "detail": "Explanation of the main idea"}
  ],
  "concepts": [
    {"term": "Technical Term", "explanation": "What it means and why it matters"}
  ],
  "action_items": [
    {"action": "Review the referenced paper", "priority": "high"},
    {"action": "Try the suggested exercise", "priority": "medium"}
  ],
  "markdown_raw": "# Video Title — Structured Summary\n\n## Summary\n...",
  "language": "en",
  "created_at": "2026-05-29T12:00:00Z",
  "updated_at": "2026-05-29T12:00:00Z"
}
```

---

### PUT /api/v1/documents/{document_id}

Update a saved document (edit mode).

**Request**:
```json
{
  "summary": "Updated summary text",
  "key_points": [...],
  "timeline": [...],
  "concepts": [...],
  "action_items": [...]
}
```

**Response** (200):
```json
{
  "id": "uuid",
  "updated_at": "2026-05-29T12:30:00Z"
}
```

---

### GET /api/v1/documents

List user's documents. Requires authentication.

**Query params**: `?page=1&per_page=20&sort=created_at&order=desc&search=keyword`

**Response** (200):
```json
{
  "items": [
    {
      "id": "uuid",
      "title": "Document title",
      "video": {
        "platform": "youtube",
        "thumbnail_url": "https://..."
      },
      "language": "en",
      "created_at": "2026-05-29T12:00:00Z"
    }
  ],
  "total": 42,
  "page": 1,
  "per_page": 20
}
```

---

### GET /api/v1/documents/{document_id}/export

Export document as raw Markdown file.

**Response** (200):
- Content-Type: `text/markdown; charset=utf-8`
- Content-Disposition: `attachment; filename="video-title.md"`
- Body: raw Markdown text

---

### GET /api/v1/videos/{platform}/{video_id}

Check if a video has already been processed (for extension pre-check).

**Response** (200):
```json
{
  "cached": true,
  "document_id": "uuid",
  "title": "Video Title",
  "thumbnail_url": "https://..."
}
```

**Response** (404 — not processed):
```json
{
  "cached": false
}
```

## Error Format

All errors follow a consistent structure:

```json
{
  "error": "error_code",
  "message": "Human-readable description in the user's language",
  "detail": {} // optional, additional context
}
```

**Error codes**:
| Code | HTTP | Description |
| ---- | ---- | ----------- |
| invalid_url | 400 | URL is not a supported video link |
| unsupported_platform | 400 | Platform not in supported list |
| video_unavailable | 404 | Video not found or private |
| no_subtitles_no_audio | 422 | No speech content detected |
| processing_failed | 500 | Internal processing error |
| rate_limited | 429 | Too many requests |
| unauthorized | 401 | Authentication required |
