# Orbit — Development Roadmap

Tick tasks as they are completed. Never mark a sub-phase done until all its tasks are ticked.

---

## Phase 1 — Personal (Single-User)

### Sub-Phase 1.0 — Planning & Architecture ✅
- [x] Confirm product name → **Orbit**
- [x] Confirm MVP sources → GitHub + YouTube
- [x] Confirm refresh cadence → once daily at 08:00
- [x] Confirm repo structure → monorepo
- [x] Confirm database → SQLite
- [x] Confirm LLM → local Gemma at localhost:1234
- [x] Write `docs/architecture.md`
- [x] Write `docs/database-schema.md`
- [x] Write `docs/api-contracts.md`
- [x] Write `docs/source-list.md`
- [x] Write `docs/roadmap.md`
- [x] Update `CLAUDE.md` with confirmed stack and name

---

### Sub-Phase 1.1 — Project Scaffold & Database ✅
- [ ] Ask user preference questions
- [ ] Initialize monorepo with `/frontend` and `/backend`
- [ ] Set up `backend/` — FastAPI, `pyproject.toml`, virtual environment
- [ ] Set up `frontend/` — Next.js, TypeScript, Tailwind CSS
- [ ] Configure Alembic for SQLite
- [ ] Write initial migration: `sources`, `feed_items`, `user_feedback` tables
- [ ] Run migration, verify tables exist
- [ ] Implement `GET /api/health` endpoint
- [ ] Write test: health endpoint returns `{ "status": "ok" }`
- [ ] Write test: DB connection works
- [ ] Write `.env.example` with all variables documented
- [ ] Verify both servers start cleanly
- [ ] All tests pass

---

### Sub-Phase 1.2 — First Scraper + Feed API
- [ ] Ask user preference questions
- [ ] Implement `backend/scrapers/base.py` — shared scraper interface
- [ ] Implement `backend/scrapers/github.py`
- [ ] Implement `backend/scrapers/youtube.py`
- [ ] Implement `backend/services/enrichment.py` — Gemma batch call
- [ ] Implement `backend/services/deduplication.py` — URL-based dedup
- [ ] Wire pipeline: scrape → enrich → dedup → store
- [ ] Set up APScheduler daily cron
- [ ] Implement `GET /api/feed` with pagination and source filter
- [ ] Write unit tests: GitHub and YouTube scraper parsing
- [ ] Write unit tests: deduplication logic
- [ ] Write integration test: feed endpoint shape
- [ ] Run scrapers manually, verify items appear in DB
- [ ] All tests pass

---

### Sub-Phase 1.3 — Basic Frontend Feed
- [ ] Ask user preference questions (visual direction, summary, scroll vs paginate)
- [ ] Create `FeedCard`, `FeedList`, `FeedSkeleton` components
- [ ] Implement SWR fetch on homepage
- [ ] Handle loading and empty states
- [ ] Verify responsive at 375px and 1440px
- [ ] Playwright E2E test: page loads → items visible → link works
- [ ] Accessibility pass: semantic HTML, keyboard nav, ARIA labels
- [ ] All tests pass

---

### Sub-Phase 1.4 — Source Filters
- [ ] Ask user preference questions (pill row vs sidebar, multi vs single, "All" default)
- [ ] Create `FeedFilters` component
- [ ] Wire filter state to URL query params
- [ ] Update `GET /api/feed` to support comma-separated source filter
- [ ] Mobile: filters collapse to compact selector
- [ ] Write unit test: filter query param parsing
- [ ] Playwright E2E test: select filter → feed updates → URL updates
- [ ] All tests pass

---

### Sub-Phase 1.5 — More Data Sources
- [ ] Add Reddit scraper (PRAW)
- [ ] Add X.com scraper (X API v2)
- [ ] Add arXiv scraper (RSS)
- [ ] Add conference scrapers
- [ ] Add LLM release blog scrapers
- [ ] Cross-source deduplication
- [ ] User reviews sample from each source before next is added
- [ ] All scrapers tested with mocked responses

---

### Sub-Phase 1.6 — Source Management Admin Page
- [ ] Ask user preference questions (route, password protection)
- [ ] Create `/admin/sources` page
- [ ] Add source form (POST /api/sources)
- [ ] Inline edit: name and category (PATCH)
- [ ] Status toggle: active / paused / deprecated (PATCH)
- [ ] No hard-delete
- [ ] API tests for all source CRUD endpoints
- [ ] All tests pass

---

### Sub-Phase 1.7 — Feedback & Personalization
- [ ] Ask user preference questions (storage, server vs client ranking, aggressiveness)
- [ ] Add thumbs up / thumbs down to FeedCard (optimistic UI)
- [ ] Implement POST /api/feedback
- [ ] Implement ranking service with affinity scores
- [ ] Wire ranking into GET /api/feed
- [ ] Write unit tests: ranking algorithm with fixture data
- [ ] Write integration test: feedback → feed order changes
- [ ] All tests pass

---

### Sub-Phase 1.8 — Polish, Performance & Naming
- [ ] Ask user preference questions (name confirmed, dark/light, pain points)
- [ ] Apply Orbit branding: page title, favicon, Open Graph
- [ ] Final design pass
- [ ] Polish mobile at 375px
- [ ] Lighthouse: LCP < 2.5s, CLS < 0.1, TBT < 200ms
- [ ] Handle all error states
- [ ] Full Playwright suite on mobile and desktop
- [ ] WCAG 2.2 accessibility audit
- [ ] Repo scan: remove dead code
- [ ] Phase 1 signed off

---

## Phase 2 — Multi-User (Not Started)

### Sub-Phase 2.0 — Planning
- [ ] User decides to proceed
- [ ] Ask preference questions
- [ ] Write `docs/phase2-architecture.md`
- [ ] Update schema doc with Users, Sessions, UserPreferences

### Sub-Phase 2.1 — Authentication
### Sub-Phase 2.2 — Per-User Personalization
### Sub-Phase 2.3 — Scale & Production
