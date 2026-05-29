# Tasks: video2md Core

**Input**: Design documents from `specs/001-video2md-core/`

**Prerequisites**: plan.md (required), spec.md (required), data-model.md, contracts/api.md, research.md, quickstart.md

**Tests**: Tests are OPTIONAL — not explicitly requested in the feature specification. Excluded from this task list.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Web app (monorepo)**: `apps/backend/`, `apps/web/`, `apps/extension/`, `packages/shared-types/`
- Paths shown below follow the plan.md project structure

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Monorepo initialization and project scaffolding

- [x] T001 Initialize pnpm monorepo with workspace config in pnpm-workspace.yaml and turbo.json
- [x] T002 [P] Create FastAPI project scaffold with directory structure in apps/backend/ per plan.md
- [x] T003 [P] Create Next.js project with Tailwind + shadcn/ui in apps/web/
- [x] T004 [P] Create Plasmo extension project scaffold in apps/extension/
- [x] T005 [P] Create shared-types package with package.json in packages/shared-types/
- [x] T006 Create docker-compose.yml with redis, backend, and worker services
- [x] T007 [P] Create apps/backend/requirements.txt with core dependencies (fastapi, uvicorn, celery, redis, yt-dlp, faster-whisper, openai, sqlalchemy, pydantic)
- [x] T008 [P] Create apps/backend/.env.example with all required environment variables per quickstart.md

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**CRITICAL**: No user story work can begin until this phase is complete

- [x] T009 Implement shared config module in apps/backend/app/core/config.py with Settings class (REDIS_URL, OPENAI_BASE_URL, OPENAI_API_KEY, LLM_MODEL, WHISPER_MODEL, WHISPER_DEVICE, DATABASE_URL)
- [x] T010 Implement SQLAlchemy database setup with session management in apps/backend/app/core/database.py
- [x] T011 Create Celery application factory in apps/backend/app/celery_app.py with production config (task_time_limit=1800, task_soft_time_limit=1500, visibility_timeout=2400, task_acks_late=True, prefetch_multiplier=1)
- [x] T012 Create FastAPI main app in apps/backend/app/main.py with CORS middleware, API router prefix /api/v1, and lifespan event for DB init
- [x] T013 [P] Define shared TypeScript types for Video, Task, Document in packages/shared-types/src/video.ts, packages/shared-types/src/task.ts, packages/shared-types/src/document.ts
- [x] T014 [P] Implement API client module in apps/web/lib/api-client.ts with fetch wrapper for /api/v1 endpoints and SSE support
- [x] T015 [P] Configure Next.js API proxy in apps/web/next.config.ts with rewrites to backend /api/v1/*

**Checkpoint**: Foundation ready — user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Video to Markdown Conversion (Priority: P1) MVP

**Goal**: User pastes video URL → system fetches subtitles/transcribes → LLM structures → outputs Markdown document with summary, key points, timeline, concepts, action items

**Independent Test**: Paste a YouTube video URL, verify system returns complete Markdown document with all 6 sections

### Backend Models for US1

- [x] T016 [P] [US1] Create Video model in apps/backend/app/models/video.py (id, platform, video_id, url, title, duration, language, thumbnail_url, created_at; unique constraint on platform+video_id)
- [x] T017 [P] [US1] Create Transcript model in apps/backend/app/models/transcript.py (id, video_id FK, source enum, language, content text, segments JSON, created_at)
- [x] T018 [P] [US1] Create Document model in apps/backend/app/models/document.py (id, video_id FK, user_id FK nullable, title, summary, key_points JSON, timeline JSON, concepts JSON, action_items JSON, markdown_raw text, language, model_used, created_at, updated_at)
- [x] T019 [P] [US1] Create Task model in apps/backend/app/models/task.py (id, video_id FK, user_id FK nullable, status enum, progress int, stage_label, error_message text, celery_task_id, created_at, completed_at)
- [x] T020 [US1] Create models __init__.py in apps/backend/app/models/__init__.py importing all models

### Schemas for US1

- [x] T021 [P] [US1] Create task schemas in apps/backend/app/schemas/task.py (TaskCreateRequest with url, TaskSubmitResponse with status/task_id/document_id, ProgressEvent with stage/stage_label/progress)
- [x] T022 [P] [US1] Create document schemas in apps/backend/app/schemas/document.py (DocumentResponse with all sections, DocumentListResponse with pagination, VideoInfoResponse)

### Core Services for US1

- [x] T023 [P] [US1] Implement subtitle extraction service in apps/backend/app/services/subtitle.py (detect platform from URL, extract_info via yt-dlp, try manual subs → auto subs → return None; handle Bilibili danmaku filtering and ai-* sub keys)
- [x] T024 [P] [US1] Implement transcription service in apps/backend/app/services/transcription.py (download audio via yt-dlp with FFmpegExtractAudio postprocessor, transcribe with faster-whisper turbo model, return segments with timestamps)
- [x] T025 [P] [US1] Implement LLM structuring service in apps/backend/app/services/llm.py (call OpenAI-compatible API with configurable base_url, prompt template for extracting summary/key_points/timeline/concepts/action_items from transcript, parse structured JSON response)
- [x] T026 [P] [US1] Implement Markdown generation service in apps/backend/app/services/markdown.py (render Document fields into structured Markdown string with all 6 sections: title, summary, key_points, timeline with timestamps, concepts, action_items)

### Celery Task for US1

- [x] T027 [US1] Implement video processing Celery task in apps/backend/app/tasks/process_video.py (pipeline: update_state fetching → subtitle.py → update_state transcribing → transcription.py fallback → update_state processing → llm.py → update_state generating → markdown.py → update_state done; include SoftTimeLimitExceeded handler, temp file cleanup, Redis result caching via video_result:{hash} with 7-day TTL)

### Deduplication for US1

- [x] T028 [US1] Implement Redis deduplication in apps/backend/app/services/dedup.py (video_url_hash function, check-before-process with SET NX on video_job:{hash} 24h TTL, return cached/processing/queued status)

### API Routers for US1

- [x] T029 [US1] Implement tasks router in apps/backend/app/routers/tasks.py (POST /api/v1/tasks — validate URL, check dedup, queue Celery task, return status; GET /api/v1/tasks/{task_id}/progress — SSE endpoint streaming progress events)
- [x] T030 [US1] Implement documents router in apps/backend/app/routers/documents.py (GET /api/v1/documents/{id} — return full document with video info)
- [x] T031 [US1] Implement videos router in apps/backend/app/routers/videos.py (GET /api/v1/videos/{platform}/{video_id} — check if already processed, return cached status)
- [x] T032 [US1] Register all routers in apps/backend/app/main.py

### Frontend for US1

- [x] T033 [P] [US1] Create URL input component in apps/web/components/url-input.tsx (input field with paste detection, URL validation, submit button, loading state)
- [x] T034 [P] [US1] Create progress tracker component in apps/web/components/progress-tracker.tsx (SSE connection to /tasks/{id}/progress, display stage_label + progress bar, auto-redirect on completion)
- [x] T035 [P] [US1] Create Markdown viewer component in apps/web/components/markdown-viewer.tsx (render markdown_raw with syntax highlighting, display all 6 sections)
- [x] T036 [US1] Create landing page in apps/web/app/page.tsx (URL input hero section, recent documents section)
- [x] T037 [US1] Create task progress page in apps/web/app/tasks/[id]/page.tsx (progress tracker → document viewer on completion)
- [x] T038 [US1] Create root layout in apps/web/app/layout.tsx (global styles, header with navigation, font setup)

**Checkpoint**: At this point, User Story 1 should be fully functional — user can paste a video URL and get a structured Markdown document via the Web UI

---

## Phase 4: User Story 2 - Browser Extension One-Click (Priority: P2)

**Goal**: User browsing YouTube/Bilibili clicks extension icon → popup shows generated Markdown → copy to clipboard

**Independent Test**: Install extension, navigate to YouTube video page, click extension icon, verify Markdown appears in popup

### Extension Core for US2

- [x] T039 [P] [US2] Create background service worker in apps/extension/background/index.ts (initialize extension, set up message listeners)
- [x] T040 [P] [US2] Implement submit-task message handler in apps/extension/background/messages/submit-task.ts (receive video URL from popup, call POST /api/v1/tasks, return task_id)
- [x] T041 [P] [US2] Implement get-task-status message handler in apps/extension/background/messages/get-task-status.ts (poll GET /api/v1/tasks/{id}/progress via SSE, relay progress to popup)
- [x] T042 [P] [US2] Create YouTube content script in apps/extension/contents/youtube.ts (PlasmoCSConfig matching youtube.com/watch*, extract video URL from page)
- [x] T043 [P] [US2] Create Bilibili content script in apps/extension/contents/bilibili.ts (PlasmoCSConfig matching bilibili.com/video/*, extract BV ID from URL path)
- [x] T044 [US2] Create popup UI in apps/extension/popup/index.tsx (display current video info, "Generate Markdown" button, progress bar during processing, rendered Markdown result, "Copy" button for clipboard)
- [x] T045 [US2] Configure extension manifest in apps/extension/package.json (host_permissions for backend URL, permissions: storage, scripting, tabs, cookies)

**Checkpoint**: Extension fully functional — one-click Markdown generation from YouTube/Bilibili video pages

---

## Phase 5: User Story 3 - Document Editing & Management (Priority: P3)

**Goal**: User views generated Markdown → edits content → saves → manages document library with search and export

**Independent Test**: Generate a document, enter edit mode, modify summary, save, verify changes persist, export as .md file

### Backend for US3

- [x] T046 [P] [US3] Add PUT /api/v1/documents/{id} endpoint in apps/backend/app/routers/documents.py (accept partial updates to summary/key_points/timeline/concepts/action_items, update updated_at)
- [x] T047 [P] [US3] Add GET /api/v1/documents endpoint in apps/backend/app/routers/documents.py (paginated list with search, sort by created_at/title, filter by user_id)
- [x] T048 [P] [US3] Add GET /api/v1/documents/{id}/export endpoint in apps/backend/app/routers/documents.py (return markdown_raw as text/markdown with Content-Disposition attachment header)

### Frontend for US3

- [x] T049 [P] [US3] Create Markdown editor component in apps/web/components/markdown-editor.tsx (inline editable fields for summary, key_points, timeline, concepts, action_items; save button with PUT request)
- [x] T050 [P] [US3] Create document list component in apps/web/components/document-list.tsx (paginated list with search input, sort controls, thumbnail preview, click to navigate)
- [x] T051 [US3] Create document view/edit page in apps/web/app/documents/[id]/page.tsx (toggle between viewer and editor mode, export button)
- [x] T052 [US3] Create document list page in apps/web/app/documents/page.tsx (document list with search and pagination)

**Checkpoint**: All user stories independently functional — full product experience available

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T053 [P] Add structured logging with loguru throughout backend services in apps/backend/app/services/
- [x] T054 [P] Add error handling middleware in apps/backend/app/main.py (catch all exceptions, return consistent error format per contracts/api.md)
- [x] T055 [P] Create backend Dockerfile in apps/backend/Dockerfile (Python 3.11-slim, install ffmpeg, copy requirements, expose port 8000)
- [x] T056 [P] Add loading skeletons and error states to all frontend pages in apps/web/components/
- [x] T057 [P] Add responsive design and mobile-friendly layout in apps/web/app/layout.tsx
- [x] T058 Create backend worker entry point in apps/backend/worker.py (Celery worker with gevent pool, concurrency=20, prefetch_multiplier=1)
- [x] T059 [P] Verify quickstart.md instructions by running the full local development setup end-to-end

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Setup completion — BLOCKS all user stories
- **User Stories (Phase 3-5)**: All depend on Foundational phase completion
  - US1 (Phase 3): Can start after Foundational — no dependencies on other stories
  - US2 (Phase 4): Logically depends on US1 backend API being available, but extension code can be developed in parallel
  - US3 (Phase 5): Depends on US1 document viewing being complete (extends it with editing)
- **Polish (Phase 6)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) — no dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) — extension UI code is independent, but end-to-end testing requires US1 backend
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) — editing API extends US1's document router

### Within Each User Story

- Models before services
- Services before Celery tasks
- Celery tasks before API routers
- API routers before frontend components
- Core components before pages

### Parallel Opportunities

- All Setup tasks marked [P] can run in parallel
- All Foundational tasks marked [P] can run in parallel
- Within US1: T016-T019 models in parallel, T023-T026 services in parallel, T021-T022 schemas in parallel
- Within US1: T033-T035 frontend components in parallel
- Within US2: T039-T043 extension modules in parallel
- Within US3: T046-T048 backend endpoints in parallel, T049-T050 frontend components in parallel
- US1 and US2 backend-agnostic code can develop in parallel

---

## Parallel Example: User Story 1

```text
# Phase 2 checkpoint reached. Launch US1 models together:
Task T016: "Video model in apps/backend/app/models/video.py"
Task T017: "Transcript model in apps/backend/app/models/transcript.py"
Task T018: "Document model in apps/backend/app/models/document.py"
Task T019: "Task model in apps/backend/app/models/task.py"

# Then launch US1 services together:
Task T023: "Subtitle service in apps/backend/app/services/subtitle.py"
Task T024: "Transcription service in apps/backend/app/services/transcription.py"
Task T025: "LLM service in apps/backend/app/services/llm.py"
Task T026: "Markdown service in apps/backend/app/services/markdown.py"

# Then launch US1 frontend components together:
Task T033: "URL input in apps/web/components/url-input.tsx"
Task T034: "Progress tracker in apps/web/components/progress-tracker.tsx"
Task T035: "Markdown viewer in apps/web/components/markdown-viewer.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL — blocks all stories)
3. Complete Phase 3: User Story 1 (23 tasks)
4. **STOP and VALIDATE**: Test US1 independently — paste YouTube URL, get Markdown
5. Deploy MVP if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy (MVP!)
3. Add User Story 2 → Test independently → Deploy (extension support)
4. Add User Story 3 → Test independently → Deploy (editing & management)
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1 (backend pipeline + Web UI)
   - Developer B: User Story 2 (extension — can start popup/content scripts in parallel)
3. US3 starts after US1's document viewing is complete

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence
