# Orbit — System Architecture

## Product Name
**Orbit** — Stay in orbit with AI.

## System Overview

Orbit is a local-first, personal AI news aggregator. All data stays on your machine.
No cloud database, no external LLM API keys. The scraper runs on a daily schedule,
enriches items using a locally running Gemma model, and serves them through a FastAPI
backend to a Next.js frontend.

```
┌─────────────────────────────────────────────────────────────┐
│                        YOUR MACHINE                         │
│                                                             │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   Next.js    │    │   FastAPI    │    │    SQLite    │  │
│  │  (frontend)  │◄──►│  (backend)   │◄──►│   orbit.db   │  │
│  │  :3000       │    │  :8000       │    │              │  │
│  └──────────────┘    └──────┬───────┘    └──────────────┘  │
│                             │                               │
│                    ┌────────▼────────┐                      │
│                    │   APScheduler   │                      │
│                    │  (daily cron)   │                      │
│                    └────────┬────────┘                      │
│                             │                               │
│              ┌──────────────┼──────────────┐               │
│              ▼              ▼              ▼               │
│        ┌──────────┐  ┌──────────┐  ┌──────────┐           │
│        │  GitHub  │  │ YouTube  │  │  (more   │           │
│        │ scraper  │  │ scraper  │  │  later)  │           │
│        └────┬─────┘  └────┬─────┘  └──────────┘           │
│             │              │                                │
│             └──────┬───────┘                               │
│                    ▼                                        │
│           ┌─────────────────┐                              │
│           │   Gemma model   │                              │
│           │  localhost:1234 │                              │
│           │ google/gemma-4  │                              │
│           └─────────────────┘                              │
└─────────────────────────────────────────────────────────────┘
```

## Component Responsibilities

### Frontend — Next.js (localhost:3000)
- Renders the feed as a responsive, mobile-first UI
- Fetches data from FastAPI via SWR (stale-while-revalidate)
- Manages filter state in URL query params
- Sends feedback (thumbs up/down) to the feedback API
- Admin page at `/admin/sources` for source management

### Backend — FastAPI (localhost:8000)
- Exposes REST API for feed, feedback, and sources
- Applies ranking logic before returning feed items
- Runs APScheduler for daily scraper jobs
- Orchestrates the enrich → deduplicate → store pipeline

### Scrapers — `backend/scrapers/`
- One file per source (`github.py`, `youtube.py`, …)
- Each scraper inherits from `base.py` (shared interface)
- Fetches raw items, passes new ones to enrichment service

### Enrichment Service — `backend/services/enrichment.py`
- Calls local Gemma model in batches of 5–10 items
- Generates a 1–2 sentence summary per item
- Endpoint: `POST http://localhost:1234/api/v1/chat`
- Model: `google/gemma-4-e4b`
- Parses response: extracts `output[]` entry where `type == "message"`

### Deduplication Service — `backend/services/deduplication.py`
- Checks incoming items against existing DB entries by URL (exact match)
- Skips items already present in the database

### Ranking Service — `backend/services/ranking.py`
- Scores feed items based on accumulated user feedback
- Items from liked sources and categories score higher
- Returns a ranked list for the feed API

### Database — SQLite (`orbit.db`)
- Single local file, zero configuration
- Managed via SQLAlchemy ORM + Alembic migrations
- Tables: `sources`, `feed_items`, `user_feedback`

## Data Flow — Daily Scrape Cycle

```
APScheduler (daily 08:00)
    │
    ├─► GitHub scraper  ──► raw items
    └─► YouTube scraper ──► raw items
                │
                ▼
    Deduplication check (URL match vs DB)
                │
                ▼
    New items only ──► Enrichment (Gemma, batched 5–10)
                │
                ▼
    Enriched items ──► Store in SQLite (feed_items)
```

## Data Flow — Feed Request

```
Browser (Next.js)
    │
    GET /api/feed?source=github&page=1&limit=20
    │
    ▼
FastAPI
    │
    ├─► Query SQLite (feed_items JOIN sources)
    ├─► Apply ranking (user_feedback scores)
    └─► Return paginated JSON
    │
    ▼
Next.js renders FeedCard components
```

## Key Design Decisions

| Decision | Choice | Reason |
|---|---|---|
| Local database | SQLite | Zero config, no cloud account, easy backup (single file) |
| Local LLM | Gemma via LM Studio | No API key, no cost, no rate limits, works offline |
| Scheduler | APScheduler (in-process) | No Redis needed, simple daily cron inside FastAPI |
| Monorepo | `/frontend` + `/backend` | Single git history, easier to run together |
| No auth (Phase 1) | Skip entirely | Single user — not worth the added complexity |
| Sources in DB | Not hardcoded | Add/remove/pause sources via admin UI without code changes |

## Environment Variables

All documented in `.env.example` at repo root:

```
# Backend
SQLITE_DB_PATH=./orbit.db
GEMMA_API_URL=http://localhost:1234/api/v1/chat
GEMMA_MODEL=google/gemma-4-e4b
SCRAPE_SCHEDULE_HOUR=8
GITHUB_TOKEN=                 # optional — increases GitHub API rate limit
YOUTUBE_API_KEY=              # required for YouTube Data API v3

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000
```
