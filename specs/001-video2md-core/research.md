# Research: video2md Core

**Feature**: 001-video2md-core
**Date**: 2026-05-29

## Decision 1: yt-dlp Subtitle Extraction Strategy

**Decision**: Use yt-dlp Python API with `extract_info(download=False)` for metadata-first approach, then fetch subtitle content via URL.

**Rationale**:
- yt-dlp provides `info['subtitles']` (manual) and `info['automatic_captions']` (auto) dicts
- Subtitle download URLs are available in the info dict — no need to write files to disk
- Bilibili caveat: auto-generated subs appear under `info['subtitles']` (not `automatic_captions`), with keys like `ai-en`, `ai-zh`
- Bilibili `danmaku` entries should be filtered out (not real subtitles)

**Alternatives considered**:
- youtube-transcript-api: YouTube-only, no Bilibili support — rejected
- Manual HTML scraping: fragile, platform-specific — rejected

**Key patterns**:
```
1. extract_info(url, download=False) → metadata + subtitle URLs
2. Check info['subtitles'][lang] → manual subs (preferred)
3. Check info['automatic_captions'][lang] → auto subs (fallback)
4. Download subtitle text via requests.get(sub_url)
5. No subs available → trigger Whisper fallback
```

## Decision 2: Whisper ASR — faster-whisper

**Decision**: Use `faster-whisper` with CTranslate2 backend, `turbo` model, INT8 quantization on CPU.

**Rationale**:
- 4x faster than openai/whisper with identical accuracy
- ~50% less memory (turbo model: ~2GB INT8 on CPU)
- Built-in VAD (Voice Activity Detection) skips silence for dramatic speedup
- Batched inference for throughput
- Works on CPU — no GPU required for initial deployment
- Auto language detection with probability scores

**Alternatives considered**:
- openai/whisper: 4x slower, higher memory — rejected
- OpenAI Whisper API: $0.006/min, network dependent, vendor lock-in — rejected for primary path
- Local whisper.cpp: requires C++ compilation, less Pythonic — rejected

**Model selection**: `turbo` — nearly as accurate as large-v3, significantly faster, ~2GB VRAM/INT8.

## Decision 3: LLM Integration — OpenAI-Compatible API

**Decision**: Use `openai` Python SDK with configurable `base_url` to support any OpenAI-compatible provider.

**Rationale**:
- User explicitly requested OpenAI-compatible API format
- Enables switching between providers (OpenAI, DeepSeek, local models via Ollama) without code changes
- `openai` SDK is the de facto standard — most providers maintain compatibility
- Configuration via `OPENAI_BASE_URL` and `OPENAI_API_KEY` environment variables

**Key patterns**:
```python
from openai import OpenAI
client = OpenAI(
    base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1"),
    api_key=os.getenv("OPENAI_API_KEY"),
)
```

## Decision 4: FastAPI + Celery Architecture

**Decision**: Separate FastAPI and Celery processes sharing common config module. SSE for real-time progress.

**Rationale**:
- SSE (Server-Sent Events) is simpler than WebSocket for unidirectional progress updates
- Celery `update_state()` with custom meta provides stage-based progress tracking
- Redis Pub/Sub can replace polling for zero-latency updates if needed
- Dedicated queue `video_processing` with `prefetch_multiplier=1` prevents task hoarding

**Alternatives considered**:
- WebSocket: overkill for unidirectional progress — rejected
- Polling only: 1-second latency, unnecessary Redis load — SSE preferred
- In-process background tasks: no persistence, no scaling — rejected

**Key configuration**:
```
task_time_limit=1800 (30min hard kill)
task_soft_time_limit=1500 (25min graceful)
visibility_timeout=2400 (40min, > task_time_limit)
task_acks_late=True
prefetch_multiplier=1
```

## Decision 5: Result Deduplication

**Decision**: Redis-based deduplication with two key namespaces: `video_result:{hash}` (7-day TTL) and `video_job:{hash}` (24-hour TTL).

**Rationale**:
- Atomic `SET NX` prevents duplicate processing of same URL
- 7-day result cache avoids repeated LLM costs for popular videos
- 24-hour job lock auto-releases if worker crashes (safety net)
- Same UUID for both Redis job ID and Celery task_id simplifies lookups

## Decision 6: Frontend-Backend Communication

**Decision**: Next.js `rewrites` in `next.config.ts` to proxy `/api/*` to FastAPI backend.

**Rationale**:
- Zero code, works on Vercel out of the box
- Browser sees same-origin requests — no CORS issues
- Clean separation: frontend on Vercel, backend on Railway

**Alternatives considered**:
- CORS middleware on FastAPI: requires origin management — rejected
- Route handler proxy: more code, no benefit over rewrites — rejected

## Decision 7: Browser Extension Architecture

**Decision**: Plasmo framework with background service worker routing all API calls. Cookie-based auth sharing.

**Rationale**:
- Plasmo auto-generates manifest.json from package.json
- Background service worker bypasses CORS for API calls
- `@plasmohq/messaging` provides type-safe popup-to-background communication
- Content scripts detect YouTube/Bilibili video pages via URL pattern matching
- Auth shared via `chrome.cookies` API — background worker monitors web app session cookie

## Decision 8: Monorepo Structure

**Decision**: pnpm workspaces + Turborepo with `apps/backend`, `apps/web`, `apps/extension`, `packages/shared-types`.

**Rationale**:
- Each app builds and deploys independently
- Shared TypeScript types between web and extension
- Plasmo requires React explicitly installed in its own package.json (known issue)
- Turborepo provides caching and parallel builds
