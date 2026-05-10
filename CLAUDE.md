# CLAUDE.md — AI Development Tracker

> This file governs how Claude builds this project. Read it fully before taking any action.
> All product decisions live in `ideas_v2.md`. Treat it as the source of truth.

---

## Project Overview

A personal AI news aggregator — a single curated feed that pulls from GitHub, arXiv, Reddit,
X.com, LinkedIn, YouTube, conferences, and top researchers. Items are filtered by source,
ranked by relevance, and personalized over time via thumbs up / thumbs down feedback.

- **Phase 1:** Single-user, no auth, personal daily driver
- **Phase 2:** Multi-user with authentication and per-user personalization

Full product decisions and rationale: `ideas_v2.md`

---

## Non-Negotiable Rules

1. **Never build before planning.** Every phase and sub-phase begins with a planning step.
2. **Ask before proceeding.** At the end of every sub-phase, stop and ask for user confirmation before moving to the next one.
3. **One sub-phase at a time.** Complete, test, and get approval before continuing.
4. **No feature creep.** Build only what is scoped to the current sub-phase.
5. **Tests before shipping.** Every feature must have passing tests before it is considered done.
6. **Python backend only.** Never introduce Node.js, Express, or non-Python backend code.
7. **Sources are database config, not code.** Never hardcode a source URL or name in application logic.
8. **Never store full article content.** Only title, URL, LLM-generated summary, source, and date.
9. **Batch all LLM calls.** Never call Gemini once per item — always batch 5–10 items per call.

---

## Tech Stack

| Layer | Choice | Notes |
|---|---|---|
| Frontend framework | Next.js (App Router) + TypeScript | File-based routing, SSR, Vercel deployment |
| Styling | Tailwind CSS | Mobile-first by default |
| Backend | FastAPI (Python) | Async, familiar, great for data pipelines |
| Database | SQLite | Local, zero-config, file-based — no cloud setup needed |
| ORM | SQLAlchemy + Alembic | Python-native, works seamlessly with SQLite |
| Client state | Zustand | Lightweight, minimal boilerplate |
| Server state | SWR / React Query | Stale-while-revalidate, background refresh |
| Scraping | Playwright (Python) + BeautifulSoup | JS-rendered + static HTML, all in Python |
| LLM enrichment | Gemma (local, via LM Studio) | `POST localhost:1234/api/v1/chat`, model: `google/gemma-4-e4b` — no API key, no cost, no rate limits |
| Scheduled jobs | APScheduler | Python-native, lightweight, no Redis dependency needed |
| Auth (Phase 2) | FastAPI + JWT / OAuth2 | Built-in OAuth2 support in FastAPI |
| Deployment | Vercel (frontend) + Railway (backend) | Phase 1; scale in Phase 2 as needed |

### Local LLM API Contract

```python
# Enrichment call shape
POST http://localhost:1234/api/v1/chat
{
  "model": "google/gemma-4-e4b",
  "system_prompt": "...",
  "input": "..."
}

# Response — extract output where type == "message"
{
  "output": [
    { "type": "reasoning", "content": "..." },  # skip
    { "type": "message",   "content": "..." }   # use this
  ]
}
```

Always extract the `message` type from `output` array. Ignore `reasoning` entries.

---

## How Each Sub-Phase Works

```
1. Claude reads the sub-phase definition below
2. Claude asks the user the preference questions listed for that sub-phase
3. User answers → Claude confirms the plan out loud before writing any code
4. Claude builds only what is scoped to this sub-phase
5. Claude runs all tests and verifies they pass
6. Claude summarises what was built
7. Claude asks: "Ready to move to [next sub-phase]?"
8. User confirms → proceed
```

Never skip steps 2, 3, 5, or 7.

---

## Phase 1 — Personal (Single-User)

---

### Sub-Phase 1.0 — Planning & Architecture

**Goal:** Written plan approved by the user. Zero code written in this sub-phase.

**Preference questions to ask the user:**
- Which 2 data sources should be integrated first in the MVP? (Recommended: arXiv + GitHub)
- Content refresh cadence: daily, every 2 days, or other?
- Do you have a Supabase project ready, or should we set one up together?
- Do you have a Gemini API key ready?
- Monorepo (single repo with `/frontend` + `/backend` folders) or two separate repos?
- Do you have a product name in mind yet?

**Deliverables — documents only, no code:**
- `docs/architecture.md` — system diagram, data flow, component responsibilities
- `docs/database-schema.md` — all tables, columns, types, constraints, relationships
- `docs/api-contracts.md` — every API endpoint with request/response shapes
- `docs/source-list.md` — initial curated list of sources to seed the DB
- `docs/roadmap.md` — detailed task checklist for all remaining sub-phases

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/plan` | Generate structured implementation plan with milestones |
| `/architecture-decision-records` | Document key decisions: monorepo vs polyrepo, scheduler choice, enrichment strategy |
| `/api-design` | Design and validate all REST API contracts before building |
| `/deep-research` | Research rate limits, API auth, and scraping complexity per source |
| `/search-first` | Find existing Python libraries for each source before writing custom scrapers |
| `/postgres-patterns` | Design schema with correct indexes, constraints, and foreign keys |

**Done when:** All five docs exist, user has reviewed and approved. No code yet.

---

### Sub-Phase 1.1 — Project Scaffold & Database

**Goal:** Repo structure, database connected, both servers running locally, schema migrated.

**Preference questions to ask the user:**
- Local PostgreSQL for dev, or connect directly to Supabase from day one?
- Do you want a `Makefile` for common commands (start, test, migrate, lint)?
- Confirm the agreed repo structure before scaffolding.

**Deliverables:**
- Repo initialized with agreed structure (monorepo or split)
- FastAPI app running at `localhost:8000` with `/health` endpoint returning `{ "status": "ok" }`
- Next.js app running at `localhost:3000` with a placeholder homepage
- Alembic configured and connected to the database
- Initial migration run: `sources`, `feed_items`, `user_feedback` tables created
- `.env.example` documenting every required environment variable
- All tests green (health check + DB connection tests)

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/python-patterns` | Project layout, `pyproject.toml`, virtual environment, module structure |
| `/backend-patterns` | FastAPI router layout, dependency injection, error handling setup |
| `/frontend-patterns` | Next.js App Router structure, component folder conventions |
| `/database-migrations` | Alembic init, first migration, rollback setup |
| `/tdd-workflow` | Write health check and DB connection tests before implementing |

**Done when:** Both servers start cleanly, DB connects, migration runs, all tests pass.

---

### Sub-Phase 1.2 — First Scraper + Feed API

**Goal:** One working end-to-end pipeline: scrape → enrich → store → serve via API.

**Preference questions to ask the user:**
- Confirm first source (recommended: arXiv).
- How many items per scraper run? (e.g. 20 most recent)
- Should the scraper run on a schedule now, or trigger manually for this sub-phase?

**Deliverables:**
- `backend/scrapers/arxiv.py` — fetches latest AI papers from the arXiv API
- Gemini Flash enrichment: 1–2 sentence summary generated per item, batched 5–10 at a time
- Fallback chain implemented: `gemini-2.0-flash → gemini-2.5-flash → gemini-flash-lite`
- Deduplication: items already in DB (matched by URL) are skipped
- `GET /api/feed` — returns paginated feed items
- `GET /api/feed?source=arxiv&page=1&limit=20` — filtered and paginated
- Unit tests: scraper parsing, deduplication logic
- Integration test: feed endpoint returns correct shape

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/data-scraper-agent` | Core pipeline pattern: collect → enrich → deduplicate → store |
| `/cost-aware-llm-pipeline` | Batch Gemini calls, fallback chain on quota exhaustion, token tracking |
| `/python-patterns` | Async scraper design with `httpx`, structured logging |
| `/python-testing` | pytest fixtures for scraper tests, mock external HTTP calls with `respx` |
| `/api-design` | Validate endpoint against contracts in `docs/api-contracts.md` |
| `/tdd-workflow` | Write all tests before implementing the scraper and endpoint |

**Done when:** arXiv items appear in DB, feed API returns them, all tests pass.

---

### Sub-Phase 1.3 — Basic Frontend Feed

**Goal:** The feed displays live items from the API. Looks intentional, not like a template.

**Preference questions to ask the user:**
- Pick a visual direction: editorial / dark minimal / light clean / bento / neo-brutalist / other?
- Should cards show the AI-generated summary, or just title + source + date + link?
- Infinite scroll or paginated with page numbers?

**Deliverables:**
- Homepage displays feed items fetched live from the FastAPI backend via SWR
- Each card shows: title, source name, category tag, date, summary (if chosen), link
- Fully responsive — verified at 375px (mobile) and 1440px (desktop)
- Loading skeleton shown while fetching
- Empty state handled (no items yet)
- No placeholder or mock data — only real DB content

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/frontend-patterns` | SWR data fetching, component composition, loading states |
| `/design-system` | Card design, typography scale, spacing tokens — no Tailwind template defaults |
| `/e2e-testing` | Playwright: page loads → items visible → clicking link navigates to source |
| `/accessibility` | Semantic HTML, keyboard navigation, ARIA labels on interactive elements |

**Done when:** Feed renders live data, passes E2E test, looks deliberate on both mobile and desktop.

---

### Sub-Phase 1.4 — Source Filters

**Goal:** User can filter the feed by source type. State persists in the URL.

**Preference questions to ask the user:**
- Filter UI: horizontal pill row (desktop) collapsing to bottom sheet (mobile), or sidebar?
- Multi-select (several filters active at once) or single-select?
- Should "All" be the default when no filter is selected?

**Deliverables:**
- Filter UI component with one pill/tab per source type
- `GET /api/feed?source=arxiv,github` — API supports comma-separated multi-source filter
- Active filter state stored in URL query params (shareable links)
- Mobile: filters collapse into a compact dropdown or bottom sheet
- Filter component tests (unit) + E2E test (select filter → feed updates → URL updates)

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/frontend-patterns` | URL state management with `useSearchParams`, filter component composition |
| `/api-design` | Multi-value query param parsing and validation in FastAPI |
| `/e2e-testing` | Playwright: apply filter → verify feed changes → verify URL reflects selection |

**Done when:** Filters work on all screen sizes, URL state persists on refresh, tests pass.

---

### Sub-Phase 1.5 — More Data Sources

**Goal:** Add remaining sources one at a time. Validate quality before moving to the next.

**Preference questions to ask before each new source:**
- Which source to add next?
- What specific accounts, subreddits, channels, or search queries should it pull from?
- Do you have the necessary API credentials for this source?

**Suggested order (user confirms):**
1. GitHub — trending repos and new AI releases
2. Reddit — r/MachineLearning, r/LocalLLaMA, r/artificial
3. YouTube — specific curated AI channels (user provides list)
4. X.com — specific curated accounts (user provides list)
5. LinkedIn — researcher and company posts
6. Conference pages — ICML, NeurIPS, ICLR, CVPR
7. LLM model release blogs — OpenAI, Anthropic, Google, Meta
8. AI product launches

**For each source:**
- New scraper in `backend/scrapers/<source>.py`
- Source entry created in the `sources` table
- Enriched via the same Gemini Flash batch pipeline
- Cross-source deduplication (same item from arXiv and Reddit appears only once)
- Tests for the new scraper (mocked HTTP responses)
- User reviews a sample of items from the new source before proceeding to the next

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/data-scraper-agent` | Scraper pattern adapted to each source type |
| `/x-api` | X.com OAuth, bearer token setup, search and timeline endpoints |
| `/search-first` | Find existing Python clients (PRAW for Reddit, youtube-data-api, etc.) before writing from scratch |
| `/python-testing` | Mock source APIs, test parsing and deduplication logic per source |
| `/cost-aware-llm-pipeline` | Verify new source volume stays within Gemini free tier budget |

**Done when:** Each source produces clean, relevant items. User approves quality before next source begins.

---

### Sub-Phase 1.6 — Source Management Admin Page

**Goal:** Manage sources from the UI — no code changes needed to add, edit, or deprecate a source.

**Preference questions to ask the user:**
- Separate `/admin` route or a settings panel inside the main UI?
- Should the admin page have any access protection (e.g. a simple password) or left open?

**Deliverables:**
- `/admin/sources` page listing all sources with name, URL, category, and current status
- Add new source: paste URL, set name and category, submit
- Edit: update name or category inline
- Toggle status: `active → paused → deprecated` (and back)
- Deprecated sources excluded from scraper runs but remain in DB permanently
- No hard-delete functionality

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/frontend-patterns` | Settings page layout, form handling, optimistic UI updates |
| `/backend-patterns` | CRUD endpoints for sources, status enum validation, soft-delete pattern |
| `/database-migrations` | Confirm `sources` table schema matches all UI requirements |

**Done when:** Sources can be fully managed from the UI without touching code or the database directly.

---

### Sub-Phase 1.7 — Feedback & Personalization

**Goal:** Thumbs up / thumbs down on items; feed re-ranks based on accumulated feedback.

**Preference questions to ask the user:**
- Store feedback in the database or localStorage for Phase 1?
- Should re-ranking happen server-side (API returns pre-ranked results) or client-side?
- How aggressive should re-ranking be? (e.g. after 3 likes on arXiv → boost all arXiv items)

**Deliverables:**
- Thumbs up / thumbs down buttons on each feed card (optimistic UI update)
- `POST /api/feedback` — stores `{ item_id, rating: "up" | "down", timestamp }`
- Re-ranking logic: items from liked sources and categories surface higher in the feed
- `user_feedback` table stores all feedback with timestamps
- Feedback persists across sessions
- Unit tests for re-ranking algorithm with fixture data

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/frontend-patterns` | Optimistic UI for feedback buttons, local state update before API confirms |
| `/backend-patterns` | Feedback aggregation queries, re-ranking endpoint logic |
| `/python-patterns` | Scoring algorithm — weighted affinity scores per source and category |
| `/python-testing` | Test re-ranking with synthetic feedback fixtures |
| `/tdd-workflow` | Write ranking tests before implementing the algorithm |

**Done when:** Feedback saves correctly, feed order shifts over multiple sessions, all tests pass.

---

### Sub-Phase 1.8 — Polish, Performance & Naming

**Goal:** Production-quality UI, performance baseline met, product named and applied.

**Preference questions to ask the user:**
- Has a product name been decided? If not, brainstorm together now.
- Dark mode, light mode, or both?
- Any specific UI pain points noticed from daily use so far?

**Deliverables:**
- Final design pass — intentional hierarchy, spacing rhythm, no template-looking components
- Mobile experience polished on real device or 375px viewport
- Lighthouse targets met: LCP < 2.5s, CLS < 0.1, TBT < 200ms
- All error states handled: scraper failure, empty feed, API timeout, network error
- Product name applied to page title, `<meta>` tags, favicon, and Open Graph data
- Full Playwright suite passing across mobile and desktop viewports

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/design-system` | Full visual audit — enforce design quality, check for template patterns |
| `/e2e-testing` | Complete Playwright suite: mobile viewport, desktop, error states |
| `/accessibility` | WCAG 2.2 audit, keyboard nav, contrast ratios, reduced-motion support |
| `/deployment-patterns` | Production readiness checklist before Phase 2 begins |
| `/repo-scan` | Codebase health audit — dead code, unused deps, embedded libs |

**Done when:** User is happy, daily-driving the site, and Phase 1 is signed off.

---

## Phase 2 — Multi-User (Public)

> Phase 2 begins only when Phase 1 is stable and the user explicitly decides to open it up.

---

### Sub-Phase 2.0 — Planning

**Preference questions to ask the user:**
- Public to everyone, or invite-only / closed group?
- OAuth providers: Google, GitHub, email + password, or a combination?
- Self-hosted or managed hosting for Phase 2?

**Deliverables — documents only:**
- `docs/phase2-architecture.md` — multi-tenancy design, auth flow, data isolation model
- Updated `docs/database-schema.md` — Users, Sessions, UserPreferences, UserFeedback tables
- Migration plan: how Phase 1 single-user data maps to the multi-user schema

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/architecture-decision-records` | Document auth provider choice, multi-tenancy approach, data isolation strategy |
| `/security-review` | Threat model the multi-user system before writing any auth code |
| `/database-migrations` | Plan safe migration from single-user to multi-user schema |

---

### Sub-Phase 2.1 — Authentication

**Deliverables:**
- User sign-up and login via chosen OAuth provider(s)
- JWT session management with refresh token rotation
- All feed and feedback endpoints require valid session
- `users` and `sessions` tables in database

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/security-review` | Auth implementation checklist: token storage, rotation, expiry, CSRF |
| `/backend-patterns` | FastAPI OAuth2 middleware, `get_current_user` dependency injection |
| `/python-testing` | Test login, logout, expired token, invalid token flows |
| `/tdd-workflow` | Write auth tests before implementing any auth code |

---

### Sub-Phase 2.2 — Per-User Personalization

**Deliverables:**
- Each user has isolated feedback history and preferences
- Feed endpoint returns user-specific ranked results scoped to the authenticated user
- `user_preferences` table stores per-user affinity scores

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/backend-patterns` | Per-user query scoping, prevent data leakage between users |
| `/database-migrations` | Migrate single-user feedback data into per-user model |
| `/python-testing` | Verify users cannot access or influence each other's data |

---

### Sub-Phase 2.3 — Scale & Production

**Deliverables:**
- Production infra: Railway (FastAPI) + Vercel (Next.js)
- Connection pooling and Redis caching for feed queries
- Monitoring: error rate, scraper success rate, API p95 latency
- Alerting: notify on scraper failure or API downtime

**Skills to invoke:**
| Skill | Why |
|---|---|
| `/deployment-patterns` | Docker, health checks, zero-downtime deploy, rollback strategy |
| `/security-scan` | Final security audit of Claude config and codebase before going public |
| `/dashboard-builder` | Monitoring dashboard for scraper health, API latency, and error rates |

---

## Skills Reference

All skills live in `everything-claude-code/skills/`. Invoke with `/skill-name`.

### Always Active

| Skill | Description |
|---|---|
| `/plan` | Generate a structured implementation plan before starting any sub-phase |
| `/tdd-workflow` | Enforce test-first development — write tests before any implementation |
| `/code-review` | Quality review immediately after every feature is built |
| `/security-review` | Required before auth code, user input handling, or secrets |
| `/continuous-learning-v2` | Extract reusable instincts from each session automatically |
| `/architecture-decision-records` | Capture every meaningful architectural decision as a structured ADR |

### Python Backend

| Skill | Description |
|---|---|
| `/python-patterns` | Pythonic idioms, PEP 8, type hints, async patterns, and project layout best practices |
| `/python-testing` | pytest strategies — fixtures, mocking with `respx`/`unittest.mock`, parametrization, coverage |
| `/backend-patterns` | FastAPI router structure, dependency injection, service layer, error handling middleware |
| `/data-scraper-agent` | Full pipeline: collect → enrich (Gemini Flash, free) → deduplicate → store → learn from feedback. Runs on GitHub Actions |
| `/cost-aware-llm-pipeline` | Batch LLM calls, model routing by complexity, Gemini fallback chain, token budget tracking |
| `/x-api` | X/Twitter API — OAuth 2.0, bearer token, rate limits, timeline and search endpoints |
| `/postgres-patterns` | Schema design, indexing strategy, query optimisation, Supabase-specific best practices |
| `/database-migrations` | Alembic setup, zero-downtime schema changes, rollback strategies |
| `/iterative-retrieval` | Progressive context retrieval for multi-step scraping and enrichment pipelines |
| `/search-first` | Research existing Python libraries before writing custom scraper code |
| `/deep-research` | Multi-source research with citations — use to understand API limits and source behavior |
| `/research-ops` | Evidence-first research — fresh comparisons and recommendations from current public data |

### Frontend

| Skill | Description |
|---|---|
| `/frontend-patterns` | Next.js App Router conventions, SWR data fetching, Zustand state, component composition |
| `/design-system` | Generate and audit design systems, enforce visual consistency, eliminate template defaults |
| `/e2e-testing` | Playwright E2E tests — Page Object Model, CI integration, mobile viewport coverage |
| `/accessibility` | WCAG 2.2 audit, keyboard navigation, semantic HTML, color contrast, reduced-motion |

### API & Architecture

| Skill | Description |
|---|---|
| `/api-design` | REST conventions — resource naming, status codes, pagination, filtering, versioning, rate limiting |
| `/deployment-patterns` | CI/CD pipelines, Docker containerisation, health checks, rollback, production readiness |
| `/security-scan` | Scan Claude config and codebase for vulnerabilities, misconfigurations, injection risks |

### Monitoring & Quality

| Skill | Description |
|---|---|
| `/dashboard-builder` | Build operator dashboards for scraper health, API latency, and error rates |
| `/social-graph-ranker` | Weighted ranking across X and LinkedIn — useful for scoring researcher influence |
| `/repo-scan` | Codebase asset audit — classifies every file, detects dead code, delivers health report |

---

## Agents Reference

| Agent | When to Use |
|---|---|
| `planner` | Start of every sub-phase — generate structured implementation plan |
| `architect` | Structural decisions: schema design, service boundaries, deployment topology |
| `tdd-guide` | Any new feature — enforces write-tests-first discipline |
| `code-reviewer` | After every feature is complete |
| `security-reviewer` | Before any auth code, data-handling endpoints, or secret management |
| `python-reviewer` | After writing or modifying any Python file |
| `database-reviewer` | After schema changes or new complex queries |
| `performance-optimizer` | If Lighthouse scores drop or API latency increases unexpectedly |
| `refactor-cleaner` | End of each phase — remove dead code and unused dependencies |
| `e2e-runner` | Run and maintain the Playwright test suite |

---

## Target Project Structure

```
AI-Development-Tracker/
├── CLAUDE.md                   ← this file
├── ideas_v2.md                 ← product decisions (source of truth)
├── docs/
│   ├── architecture.md         ← created in sub-phase 1.0
│   ├── database-schema.md
│   ├── api-contracts.md
│   ├── source-list.md
│   └── roadmap.md
├── frontend/                   ← Next.js + TypeScript
│   ├── app/
│   │   ├── page.tsx
│   │   └── admin/
│   │       └── sources/
│   ├── components/
│   │   ├── feed/
│   │   │   ├── FeedCard.tsx
│   │   │   ├── FeedList.tsx
│   │   │   └── FeedFilters.tsx
│   │   └── ui/
│   └── ...
└── backend/                    ← FastAPI + Python
    ├── main.py
    ├── routers/
    │   ├── feed.py
    │   ├── feedback.py
    │   └── sources.py
    ├── scrapers/
    │   ├── base.py             ← shared scraper interface
    │   ├── arxiv.py
    │   ├── github.py
    │   ├── reddit.py
    │   ├── youtube.py
    │   ├── x.py
    │   └── ...
    ├── services/
    │   ├── enrichment.py       ← Gemini Flash batching
    │   ├── deduplication.py
    │   └── ranking.py
    ├── models/                 ← SQLAlchemy models
    ├── migrations/             ← Alembic
    └── tests/
```

---

## Progress Tracker

Update this table as sub-phases are completed.

| Sub-Phase | Status |
|---|---|
| 1.0 — Planning & Architecture | ✅ Complete |
| 1.1 — Project Scaffold & Database | ✅ Complete |
| 1.2 — First Scraper + Feed API | Not started |
| 1.3 — Basic Frontend Feed | Not started |
| 1.4 — Source Filters | Not started |
| 1.5 — More Data Sources | Not started |
| 1.6 — Source Management Admin | Not started |
| 1.7 — Feedback & Personalization | Not started |
| 1.8 — Polish, Performance & Naming | Not started |
| 2.0 — Phase 2 Planning | Not started |
| 2.1 — Authentication | Not started |
| 2.2 — Per-User Personalization | Not started |
| 2.3 — Scale & Production | Not started |
