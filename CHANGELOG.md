# Changelog

All notable changes to the **GoaJobs Platform** are recorded in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and the
project follows [Semantic Versioning](https://semver.org/) (`MAJOR.MINOR.PATCH`).

> **How to read this file:** Each release lists what was **Added** (new features),
> **Changed** (behaviour changes), **Fixed** (bug fixes), and **Security** notes.
> The newest release is always at the top.

---

## [0.3.0] — 2026-06-01 — AI job-assistant chatbot (RAG)

Added a conversational assistant so users can ask about jobs in plain language
("which jobs close soon?", "what suits a 12th pass?") instead of only browsing
and filtering.

### Added
- **Floating "Ask AI" chat widget** available on every page — chat panel with
  message history, typing indicator, clickable follow-up suggestions, and the
  source jobs each answer was based on.
- **RAG pipeline** (`services/rag.py`): retrieve relevant jobs → build context →
  generate an answer. The retrieval step is a clean swap-in point for pgVector
  semantic search later.
- **Two modes, automatic:**
  - **Demo mode** (default, no setup) — answers are generated from the retrieved
    live job data using rule-based logic. Works out of the box.
  - **Live mode** — if an LLM API key (OpenAI / Anthropic / Groq) is saved in
    Settings, that model writes the answer, grounded in the same job context.
- **Token-usage tracking** — live-mode chats record tokens, so the Dashboard's
  "Tokens Used" metric now reflects real usage.
- New endpoint `POST /chat`.

### Notes
- Answers are grounded strictly in the app's job data (the assistant is told not
  to invent jobs/deadlines). Retrieval is keyword/recency-based for now; making
  it a full pgVector semantic RAG is planned once more data accumulates.

---

## [0.2.0] — 2026-05-31 — Reliable live scraping

Made the data pipeline actually work. The first live scrape (v0.1.0) crashed and
saved nothing; this release re-architects scraping so real Goa government jobs
are pulled in and stored cleanly. **Scope: Goa only** (architecture is built to
be multi-state-capable for the future, but no other states are enabled).

### Added
- **Pluggable scraper architecture** (`app/scrapers/`): each portal is a
  self-contained source in a registry. Adding a new Goa portal is now a small,
  isolated task. Sources can be toggled on/off.
- **PDF extraction** — the scraper downloads and reads official notification
  PDFs (e.g. NHM, whose job details live entirely in PDFs), and stores the PDF
  link on each job. An **"Official PDF"** button now appears on job details when
  a PDF is available.
- **Resilient fetching** — shared HTTP fetcher with retries, timeouts, and
  backoff; PDF extractor that fails safe.
- **Per-source isolation** — each source runs and commits independently; one
  failing portal records a `failed`/`partial` metric without affecting others.
- **Auto-expiry** — jobs past their deadline are automatically marked expired so
  listings stay trustworthy.
- **New job fields**: `state` (defaults "Goa", multi-state ready), `external_id`
  (the source's own advertisement id), and `pdf_url`.
- **Lightweight in-place DB migration** — new columns are added idempotently on
  startup, so existing databases upgrade without a migration tool.

### Changed
- **CBES** scraper rewritten to read the correct table columns — real post
  titles and deadlines (previously it grabbed the department name and lost the
  date), using the stable `?id=` advertisement identifier and fetching each
  job's detail page.
- **GSSC** now targets the real advertisements page (`?page_id=1079`) instead of
  scraping homepage navigation links (which produced junk entries).
- **NHM** now reads the linked PDFs for real vacancy content.
- **Deduplication** keys off the source's advertisement id/URL (stable across
  runs) instead of the title+deadline text.

### Fixed
- **Live scrape no longer crashes on duplicates.** A repeated content-hash within
  one batch previously aborted the entire run (Postgres `UniqueViolation`) and
  rolled back everything. Now: in-batch de-duplication plus a per-row SAVEPOINT,
  so one bad row is skipped and the rest still save.

### Verified
- Live scrape committed cleanly: **CBES 5, GSSC 13, NHM 20** jobs stored; 18
  past-deadline jobs auto-expired; no crashes.

### Known gaps / next
- **GPSC** still has no live scraper (its ads are on a separate sub-page);
  covered by seed data for now.
- Maharashtra / other states deliberately **not** added (Goa-only scope).
- JS-rendered portals (e.g. those needing a headless browser) are out of scope
  for now — no Playwright dependency added.

---

## [0.1.0] — 2026-05-31 — Proof of Concept (POC)

The first working version of the platform. A complete, runnable end-to-end
application: a React web app, a Python API, a PostgreSQL database, and an
automated scraping engine, all orchestrated with Docker.

### Added — Features

**Jobs**
- Public **Jobs listing page** with responsive card grid (1/2/3 columns).
- **Search** by keyword across job title, department, and description.
- **Filters** by department, category, education level, job type, and source.
- **Status toggle** to view Active / Expired / All postings.
- **Pagination** (12 jobs per page).
- **Job detail modal** with full description, qualifications, vacancies,
  deadline, and a direct link to the official government posting.
- **Deadline awareness** — postings closing within 7 days are highlighted;
  expired postings are visually struck through.
- **20 real seed jobs** loaded automatically on first launch (sourced from
  CBES, GPSC, GSSC, and NHM Goa) so the app is useful immediately.

**Dashboard / Observability**
- **KPI cards**: total jobs, active jobs, scrape runs, and LLM tokens used.
- **Charts** (Recharts): jobs by department (bar), jobs by source (pie),
  jobs over time (line), and jobs by type (donut).
- **Recent scrape runs** table with per-source status, counts, and duration.
- Dashboard **auto-refreshes every 30 seconds**.

**Settings**
- **LLM provider management** for OpenAI, Anthropic Claude, Groq, and Ollama.
- **API key storage** with add / update / delete, masked display
  (`abcd****wxyz`), and a reveal toggle on entry.
- Provider cards show a **"Configured"** badge when a key is saved.
- **Scraping configuration** panel (interval, sources, pgVector status).

**Data Collection (Scraping Engine)**
- Scrapers for **CBES, GSSC, and NHM Goa** (httpx + BeautifulSoup).
- **Automatic scheduler** (APScheduler) refreshing data **every 24 hours**.
- **Content-hash deduplication** so the same posting is never stored twice.
- **Smart inference** of department, education level, and job type from text.
- **Manual "Refresh Data"** button to trigger an on-demand scrape.

**Platform / Infrastructure**
- **FastAPI** backend with auto-generated API docs at `/docs`.
- **PostgreSQL 16 + pgVector** database (vector search ready for future RAG).
- **Docker Compose** one-command startup for all three services.
- **CORS** configured for local development.
- **Health check** endpoint (`/health`) and Postgres healthcheck.

### Changed
- **Scrape interval set to 24 hours** (the original plan proposed 15–30 minutes).
  Data therefore refreshes once per day. *(Per client requirement.)*
- The scheduler **does not scrape on startup** — the app relies on seed data at
  boot and the first automatic scrape happens 24 hours later (or immediately
  via the manual "Refresh Data" button).

### Fixed
- Added the missing **`python-dateutil`** dependency required by the scraper's
  deadline parser (would have caused an `ImportError` during live scraping).
- Frontend Docker build changed from `npm ci` to `npm install` (no lockfile was
  committed, which made `npm ci` fail).
- Removed the obsolete `version:` key from `docker-compose.yml` to silence a
  Compose warning.

### Security
- API keys are stored in PostgreSQL and **masked in all list responses**. A
  separate internal endpoint returns the unmasked value only for backend AI
  calls.
- ⚠️ **POC limitation:** keys are stored in plaintext in the database and the
  dev database password ships in `.env`. Production hardening (encryption at
  rest, secrets manager, real credentials) is tracked for a future release.

---

## How releases are numbered

- **PATCH** (`0.1.x`) — bug fixes and small tweaks, no new features.
- **MINOR** (`0.x.0`) — new features, backward compatible.
- **MAJOR** (`x.0.0`) — large changes that may break existing behaviour.

## Planned (not yet released)

These are on the roadmap and **not** part of v0.1.0:

- User accounts, saved searches, and email/WhatsApp job alerts.
- RAG-powered semantic search and an AI assistant (uses the pgVector column and
  the LLM keys configured in Settings).
- Real token-usage recording once AI features are live (the dashboard metric
  exists but reads 0 until then).
- Encryption of stored API keys and full secrets management.
- Additional and more resilient scrapers for every Goa government portal.
