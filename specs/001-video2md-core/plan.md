# Implementation Plan: video2md Core

**Branch**: `001-video2md-core` | **Date**: 2026-05-29 | **Spec**: [spec.md](./spec.md)

**Input**: Feature specification from `specs/001-video2md-core/spec.md`

## Summary

Build an AI-driven video-to-Markdown conversion tool. Users submit video URLs (YouTube/Bilibili), the system extracts subtitles or transcribes audio, processes content through an LLM, and outputs structured Markdown documents with summary, key points, timeline, concepts, and action items. Delivered via Web UI (Next.js) and Chrome extension (Plasmo).

## Technical Context

**Language/Version**: Python 3.11+ (backend), TypeScript 5.x (frontend/extension)

**Primary Dependencies**: FastAPI, Celery, Redis, Next.js 14+, Tailwind CSS, shadcn/ui, Plasmo, yt-dlp, faster-whisper, openai SDK

**Storage**: SQLite (development), PostgreSQL (production) via SQLAlchemy

**Testing**: pytest (backend), Vitest (frontend/extension)

**Target Platform**: Web browsers (Chrome, Firefox, Safari), Chrome extension

**Project Type**: Web application (monorepo: backend + frontend + extension)

**Performance Goals**: <3 min end-to-end for 60min video, 50 concurrent tasks, <2s API response

**Constraints**: SSE-based progress, Redis deduplication, graceful degradation for long videos

**Scale/Scope**: MVP launch targeting individual users, 2 supported platforms (YouTube, Bilibili)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

| Principle | Status | Notes |
| --------- | ------ | ----- |
| I. Code Quality (Karpathy) | PASS | Each technology choice has a clear, justified purpose. No overbuilding. |
| II. Test-First Discipline | PASS | Will be enforced during implementation. Tests required before code. |
| III. UX Consistency | PASS | Unified Markdown schema, SSE progress feedback, error transparency via error codes. |
| IV. Performance | PASS | Celery async handles 50+ concurrent. faster-whisper turbo model for transcription speed. |
| Technical Constraints | PASS | Config externalized via env vars. Structured logging. Temp file cleanup. Minimized deps. |
| Development Workflow | PASS | Branch naming followed. No violations to track. |

**Result**: All gates pass. No violations to document in Complexity Tracking.

## Project Structure

### Documentation (this feature)

```text
specs/001-video2md-core/
├── plan.md              # This file
├── research.md          # Technology decisions and rationale
├── data-model.md        # Entity definitions and relationships
├── quickstart.md        # Development setup guide
├── contracts/
│   └── api.md           # REST API contract definitions
└── checklists/
    └── requirements.md  # Specification quality checklist
```

### Source Code (repository root)

```text
apps/
├── backend/              # FastAPI + Celery (deploy: Railway)
│   ├── app/
│   │   ├── main.py
│   │   ├── celery_app.py
│   │   ├── core/
│   │   │   └── config.py
│   │   ├── routers/
│   │   │   ├── tasks.py
│   │   │   ├── documents.py
│   │   │   └── videos.py
│   │   ├── models/
│   │   │   ├── video.py
│   │   │   ├── transcript.py
│   │   │   ├── document.py
│   │   │   ├── user.py
│   │   │   └── task.py
│   │   ├── schemas/
│   │   │   ├── task.py
│   │   │   └── document.py
│   │   ├── services/
│   │   │   ├── subtitle.py      # yt-dlp subtitle extraction
│   │   │   ├── transcription.py # Whisper fallback
│   │   │   ├── llm.py           # OpenAI-compatible LLM calls
│   │   │   └── markdown.py      # Markdown document generation
│   │   └── tasks/
│   │       └── process_video.py
│   ├── tests/
│   │   ├── unit/
│   │   └── integration/
│   ├── Dockerfile
│   └── requirements.txt
├── web/                  # Next.js frontend (deploy: Vercel)
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx              # Landing + URL input
│   │   ├── tasks/
│   │   │   └── [id]/
│   │   │       └── page.tsx      # Progress + result
│   │   └── documents/
│   │       ├── page.tsx          # Document list
│   │       └── [id]/
│   │           └── page.tsx      # View/Edit document
│   ├── lib/
│   │   └── api-client.ts
│   ├── components/
│   │   ├── url-input.tsx
│   │   ├── progress-tracker.tsx
│   │   ├── markdown-viewer.tsx
│   │   ├── markdown-editor.tsx
│   │   └── document-list.tsx
│   ├── next.config.ts
│   └── package.json
└── extension/           # Plasmo Chrome extension
    ├── popup/
    │   └── index.tsx
    ├── contents/
    │   ├── youtube.ts
    │   └── bilibili.ts
    ├── background/
    │   ├── index.ts
    │   └── messages/
    │       ├── submit-task.ts
    │       └── get-token.ts
    ├── assets/
    └── package.json

packages/
└── shared-types/        # Shared TypeScript types (web ↔ extension)
    ├── src/
    │   ├── video.ts
    │   ├── task.ts
    │   └── document.ts
    └── package.json

docker-compose.yml
pnpm-workspace.yaml
turbo.json
```

**Structure Decision**: Web application monorepo with pnpm workspaces + Turborepo. Three independent deployable apps sharing types via `packages/shared-types`. Backend uses standard FastAPI project layout with separate routers, models, schemas, and services directories.

## Complexity Tracking

> No constitution violations detected. All gates pass without justification needed.

| Violation | Why Needed | Simpler Alternative Rejected Because |
| --------- | ---------- | ------------------------------------ |
| (none)    | —          | —                                    |
