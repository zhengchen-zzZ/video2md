# Quickstart: video2md Core Development

## Prerequisites

- Python 3.11+
- Node.js 20+
- pnpm 9+
- Redis 7+ (local or Docker)
- FFmpeg (for audio processing)
- Docker + Docker Compose (optional, recommended)

## Project Structure

```
video2md/
├── apps/
│   ├── backend/           # FastAPI + Celery (Railway)
│   │   ├── app/
│   │   │   ├── main.py
│   │   │   ├── celery_app.py
│   │   │   ├── core/
│   │   │   │   └── config.py
│   │   │   ├── routers/
│   │   │   │   ├── tasks.py
│   │   │   │   ├── documents.py
│   │   │   │   └── videos.py
│   │   │   ├── models/
│   │   │   ├── schemas/
│   │   │   ├── services/
│   │   │   │   ├── subtitle.py      # yt-dlp subtitle extraction
│   │   │   │   ├── transcription.py # Whisper fallback
│   │   │   │   ├── llm.py           # OpenAI-compatible LLM calls
│   │   │   │   └── markdown.py      # Markdown document generation
│   │   │   └── tasks/
│   │   │       └── process_video.py
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   ├── web/               # Next.js frontend (Vercel)
│   │   ├── app/
│   │   │   ├── layout.tsx
│   │   │   ├── page.tsx
│   │   │   ├── tasks/
│   │   │   └── documents/
│   │   ├── lib/
│   │   │   └── api-client.ts
│   │   ├── components/
│   │   ├── next.config.ts
│   │   └── package.json
│   └── extension/         # Plasmo Chrome extension
│       ├── popup/
│       │   └── index.tsx
│       ├── contents/
│       │   ├── youtube.ts
│       │   └── bilibili.ts
│       ├── background/
│       │   └── messages/
│       ├── assets/
│       └── package.json
├── packages/
│   └── shared-types/      # Shared TypeScript types
├── pnpm-workspace.yaml
├── turbo.json
└── docker-compose.yml
```

## Local Development

### 1. Install dependencies

```bash
# Root setup
pnpm install

# Backend (Python)
cd apps/backend
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

### 2. Start infrastructure

```bash
# Redis only
docker run -d --name redis -p 6379:6379 redis:7-alpine

# Or full stack
docker compose up -d
```

### 3. Configure environment

```bash
# apps/backend/.env
REDIS_URL=redis://localhost:6379/0
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_API_KEY=sk-...
DATABASE_URL=sqlite:///./dev.db
```

### 4. Run services

```bash
# Terminal 1: FastAPI
cd apps/backend
uvicorn app.main:app --reload --port 8000

# Terminal 2: Celery worker
cd apps/backend
celery -A app.celery_app worker \
  --pool=gevent --concurrency=10 \
  --prefetch-multiplier=1 --loglevel=info

# Terminal 3: Next.js
cd apps/web
pnpm dev

# Terminal 4: Plasmo extension
cd apps/extension
pnpm dev
```

### 5. Verify

- API: http://localhost:8000/docs (Swagger UI)
- Web: http://localhost:3000
- Extension: Load `apps/extension/build/chrome-mv3-dev` in Chrome

## Docker Compose (Full Stack)

```yaml
services:
  redis:
    image: redis:7-alpine
    ports: ["6379:6379"]
    command: redis-server --maxmemory 256mb --maxmemory-policy allkeys-lru

  backend:
    build: ./apps/backend
    ports: ["8000:8000"]
    env_file: ./apps/backend/.env
    depends_on: [redis]

  worker:
    build: ./apps/backend
    command: celery -A app.celery_app worker --pool=gevent --concurrency=20 --prefetch-multiplier=1 --loglevel=info
    env_file: ./apps/backend/.env
    depends_on: [redis]
```

## Key Environment Variables

| Variable | Description | Default |
| -------- | ----------- | ------- |
| REDIS_URL | Redis connection URL | redis://localhost:6379/0 |
| OPENAI_BASE_URL | LLM API base URL | https://api.openai.com/v1 |
| OPENAI_API_KEY | LLM API key | (required) |
| LLM_MODEL | Model name for structuring | gpt-4o-mini |
| WHISPER_MODEL | Whisper model size | turbo |
| WHISPER_DEVICE | CPU or CUDA | cpu |
| DATABASE_URL | Database connection | sqlite:///./dev.db |
| NEXT_PUBLIC_API_URL | Backend URL for Next.js | /api (proxied) |
| PLASMO_PUBLIC_API_URL | Backend URL for extension | http://localhost:8000 |
