# Data Model: video2md Core

**Feature**: 001-video2md-core
**Date**: 2026-05-29

## Entities

### Video

Represents a source video from a supported platform.

| Field | Type | Description |
| ----- | ---- | ----------- |
| id | UUID | Primary key |
| platform | enum(youtube, bilibili) | Source platform |
| video_id | string | Platform-specific video ID (YouTube video ID, Bilibili BV ID) |
| url | string | Original video URL |
| title | string | Video title |
| duration | integer | Duration in seconds |
| language | string | Detected language code (ISO 639-1) |
| thumbnail_url | string | Thumbnail image URL |
| created_at | datetime | First seen timestamp |

**Indexes**: `(platform, video_id)` UNIQUE — one record per video regardless of submissions.

### Transcript

Text content source for a video. One video has one active transcript.

| Field | Type | Description |
| ----- | ---- | ----------- |
| id | UUID | Primary key |
| video_id | FK → Video | Associated video |
| source | enum(manual_subtitle, auto_caption, whisper_transcription) | How text was obtained |
| language | string | Language code of transcript |
| content | text | Raw transcript text |
| segments | JSON array | Timestamped segments: `[{start, end, text}]` |
| created_at | datetime | When transcript was created |

**Indexes**: `video_id` UNIQUE — one active transcript per video.

### Document

The generated Markdown document. One video can have multiple document versions (if re-generated with different settings).

| Field | Type | Description |
| ----- | ---- | ----------- |
| id | UUID | Primary key |
| video_id | FK → Video | Source video |
| user_id | FK → User | Owner (nullable for anonymous) |
| title | string | Document title (derived from video) |
| summary | text | Summary section (200-500 chars) |
| key_points | JSON array | Core viewpoints: `[{point, detail}]` |
| timeline | JSON array | Timestamped key moments: `[{timestamp, title, detail}]` |
| concepts | JSON array | Key concepts: `[{term, explanation}]` |
| action_items | JSON array | Actionable suggestions: `[{action, priority}]` |
| markdown_raw | text | Full rendered Markdown content |
| language | string | Output language |
| model_used | string | LLM model identifier |
| created_at | datetime | Generation timestamp |
| updated_at | datetime | Last edit timestamp |

**Indexes**: `video_id` — lookup by video. `(user_id, created_at DESC)` — user's document list.

### User

System user (optional for anonymous conversion).

| Field | Type | Description |
| ----- | ---- | ----------- |
| id | UUID | Primary key |
| email | string | User email |
| name | string | Display name |
| avatar_url | string | Avatar URL |
| provider | string | Auth provider (e.g., "google") |
| provider_id | string | Provider-specific user ID |
| created_at | datetime | Registration timestamp |

**Indexes**: `email` UNIQUE. `(provider, provider_id)` UNIQUE.

### Task

Tracks the processing pipeline for a video conversion request.

| Field | Type | Description |
| ----- | ---- | ----------- |
| id | UUID | Primary key (same as Celery task_id) |
| video_id | FK → Video | Target video |
| user_id | FK → User | Submitter (nullable) |
| status | enum(pending, fetching, transcribing, processing, generating, completed, failed) | Current stage |
| progress | integer | Progress percentage (0-100) |
| stage_label | string | Human-readable stage description |
| error_message | text | Error details if failed |
| celery_task_id | string | Celery task ID |
| created_at | datetime | Submission timestamp |
| completed_at | datetime | Completion timestamp |

**Indexes**: `(user_id, status)`. `celery_task_id`. `created_at DESC`.

## Entity Relationships

```
User 1───* Document (user owns many documents)
User 1───* Task (user submits many tasks)

Video 1───1 Transcript (one active transcript per video)
Video 1───* Document (one video can have multiple document versions)
Video 1───* Task (one video can have multiple processing attempts)
```

## State Transitions

### Task Status Flow

```
pending → fetching → transcribing → processing → generating → completed
    │          │           │             │             │
    └──────────┴───────────┴─────────────┴─────────────┘ → failed
```

Each transition updates `status`, `progress`, and `stage_label`. On `failed`, `error_message` is populated. On `completed`, `completed_at` is set.

### Transcript Source Priority

```
1. manual_subtitle  → preferred (highest quality)
2. auto_caption     → fallback (good quality, may have timing issues)
3. whisper_transcription → last resort (requires audio download + processing time)
```

## Validation Rules

- Video URL MUST match supported platform patterns (YouTube: `youtube.com/watch?v=*`, Bilibili: `bilibili.com/video/BV*`)
- Document summary MUST be 200-500 characters
- Key points MUST contain 5-10 items
- Timeline timestamps MUST be non-negative and within video duration
- Progress MUST be 0-100 integer
- Task can only transition to `failed` from non-terminal states
