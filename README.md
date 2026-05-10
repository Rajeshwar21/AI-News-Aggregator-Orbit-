# Orbit — Personal AI News Aggregator

A self-hosted, single-user AI news feed that pulls from GitHub, arXiv, Reddit, YouTube, X.com, LinkedIn, and more — enriched by a local LLM (Gemma via LM Studio), filtered by source, and personalized through thumbs up / thumbs down feedback.

No API keys. No cloud costs. No noise.

---

## What It Does

- **Scrapes** curated sources on a schedule (GitHub trending, arXiv new papers, Reddit AI subs, etc.)
- **Enriches** each item with a 1–2 sentence AI summary using a local Gemma model
- **Deduplicates** across sources so the same story appears only once
- **Ranks** items based on your feedback over time (liked sources surface higher)
- **Filters** the feed by source via URL-persistent pills

---

## Tech Stack

| Layer | Choice |
|---|---|
| Frontend | Next.js 15 (App Router) + TypeScript + Tailwind CSS |
| Backend | FastAPI (Python) + SQLAlchemy + Alembic |
| Database | SQLite (local, zero-config) |
| LLM Enrichment | Gemma 4 via LM Studio (`localhost:1234`) |
| Scraping | httpx + BeautifulSoup + Playwright |
| Client state | SWR (stale-while-revalidate) |
| Scheduler | APScheduler |

---

## Project Structure

```
AI-Development-Tracker/
├── frontend/               # Next.js app
│   ├── app/                # App Router pages
│   └── components/         # Feed cards, filters, skeletons
├── backend/                # FastAPI app
│   ├── routers/            # feed.py, health.py
│   ├── scrapers/           # base.py, github.py, ...
│   ├── services/           # enrichment.py, deduplication.py, pipeline.py
│   ├── models/             # SQLAlchemy ORM models
│   ├── migrations/         # Alembic migrations
│   └── tests/              # pytest test suite
└── docs/                   # Architecture, schema, API contracts, roadmap
```

---

## Prerequisites

- Python 3.11+
- Node.js 20+
- [LM Studio](https://lmstudio.ai) running locally with `google/gemma-4-e4b` loaded

---

## Getting Started

### 1. Clone

```bash
git clone https://github.com/Rajeshwar21/orbit.git
cd orbit
```

### 2. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install fastapi uvicorn sqlalchemy alembic httpx beautifulsoup4 apscheduler pytest httpx
alembic upgrade head
uvicorn main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
```

### 4. LM Studio

Start LM Studio, load `google/gemma-4-e4b`, and enable the local server on port `1234`.

Open [http://localhost:3000](http://localhost:3000).

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `GET` | `/api/feed` | Paginated feed (`?source=github&page=1&limit=20`) |
| `POST` | `/api/scrape` | Trigger a manual scrape run |

---

## Running Tests

```bash
cd backend
pytest tests/ -v
```

All 17 backend tests cover: health endpoint, database schema, scraper parsing, deduplication, feed API shape.

---

## Roadmap

| Phase | Status |
|---|---|
| 1.0 — Planning & Architecture | ✅ Complete |
| 1.1 — Project Scaffold & Database | ✅ Complete |
| 1.2 — First Scraper + Feed API | ✅ Complete |
| 1.3 — Basic Frontend Feed | ✅ Complete |
| 1.4 — Source Filters | Not started |
| 1.5 — More Data Sources | Not started |
| 1.6 — Source Management Admin | Not started |
| 1.7 — Feedback & Personalization | Not started |
| 1.8 — Polish & Performance | Not started |
| 2.x — Multi-User & Auth | Not started |

See [`docs/roadmap.md`](docs/roadmap.md) for the full breakdown.

---

## License

MIT
