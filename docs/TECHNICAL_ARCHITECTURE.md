# GoaJobs Platform — Technical Architecture

*Engineering reference: how the frontend, backend, database, data-collection,
and (planned) agentic layers fit together.*

**Version:** 0.1.0 (POC) · **Last updated:** 2026-05-31

---

## 1. High-level overview

GoaJobs is a containerised, service-oriented web application. The POC runs as
**three Docker containers** orchestrated by Docker Compose:

```
┌──────────────────────────────────────────────────────────────────────┐
│                            Docker Compose                              │
│                                                                        │
│  ┌────────────────┐      ┌────────────────┐      ┌──────────────────┐ │
│  │   frontend     │      │    backend     │      │       db         │ │
│  │  React + Vite  │      │  FastAPI       │      │  PostgreSQL 16   │ │
│  │  served by     │─────▶│  (Python 3.12) │─────▶│  + pgVector      │ │
│  │  nginx :80     │ /api │  uvicorn :8000 │ SQL  │  :5432           │ │
│  │  (host :3000)  │      │  (host :8000)  │      │                  │ │
│  └────────────────┘      └───────┬────────┘      └──────────────────┘ │
│                                  │                                     │
│                                  │ APScheduler (every 24h)            │
│                                  ▼                                     │
│                          ┌──────────────┐                            │
│                          │  Scrapers    │  httpx + BeautifulSoup     │
│                          │  CBES/GSSC/  │───▶ Goa govt websites      │
│                          │  NHM/GPSC    │                            │
│                          └──────────────┘                            │
└──────────────────────────────────────────────────────────────────────┘
```

| Layer | Technology | Container | Host port |
|-------|------------|-----------|-----------|
| Frontend | React 18, Vite, TypeScript, TailwindCSS, Recharts, React Query | `goajobs_frontend` (nginx) | **3000** |
| Backend | Python 3.12, FastAPI, SQLAlchemy, APScheduler | `goajobs_backend` (uvicorn) | **8000** |
| Database | PostgreSQL 16 + pgVector | `goajobs_db` | **5432** |

---

## 2. Request flow (how a page load works)

Example: a user opens the Jobs page and the cards appear.

```
Browser                nginx (frontend)         FastAPI (backend)        PostgreSQL
   │                          │                        │                      │
   │  GET localhost:3000      │                        │                      │
   │─────────────────────────▶│  serve index.html      │                      │
   │◀─────────────────────────│  + JS bundle           │                      │
   │                          │                        │                      │
   │  React app starts, React Query fires data calls   │                      │
   │  GET /api/jobs?page=1     │                        │                      │
   │─────────────────────────▶│  proxy_pass strips     │                      │
   │                          │  /api ─▶ backend:8000  │                      │
   │                          │───────────────────────▶│  list_jobs()         │
   │                          │                        │  SQLAlchemy query    │
   │                          │                        │─────────────────────▶│
   │                          │                        │◀─────────────────────│
   │                          │◀───────────────────────│  JobListResponse JSON│
   │◀─────────────────────────│                        │                      │
   │  React renders job cards  │                        │                      │
```

Key points:
- **In Docker**, the browser talks only to nginx on port 3000. nginx serves the
  static React build and **reverse-proxies `/api/*` to the backend** (see
  [frontend/nginx.conf](../frontend/nginx.conf)). This avoids CORS in production.
- **In local dev** (Vite on 5173), the Vite dev server proxies `/api` to
  `localhost:8000` instead (see [frontend/vite.config.ts](../frontend/vite.config.ts)).
- The frontend always calls paths beginning with `/api`; the `/api` prefix is
  stripped before the request reaches FastAPI.

---

## 3. Frontend architecture

Located in [frontend/](../frontend/).

```
src/
├── api/client.ts        # axios instance (baseURL '/api') + all API functions
├── types/index.ts       # TypeScript interfaces mirroring backend schemas
├── components/          # Sidebar, Layout, JobCard, JobDetailModal,
│                        #   FilterPanel, StatCard
├── pages/               # JobsPage, DashboardPage, SettingsPage
└── App.tsx              # React Router routes under a shared Layout
```

- **Routing** — `react-router-dom`. Three routes (`/`, `/dashboard`, `/settings`)
  render inside a shared `Layout` (sidebar + main content).
- **Data fetching** — `@tanstack/react-query`. All server data goes through
  query/mutation hooks, giving caching, background refetch, and loading/error
  states for free. The dashboard uses a 30-second `refetchInterval`.
- **Styling** — TailwindCSS with a custom theme (dark sidebar, indigo/violet
  accent, Inter font). Reusable component classes (`btn-primary`, `card`,
  `badge`, etc.) live in [frontend/src/index.css](../frontend/src/index.css).
- **Charts** — Recharts (bar, pie, line, donut) on the dashboard.
- **State** — local UI state via React `useState`; all *server* state via React
  Query. There is no global store; it isn't needed at this size.

---

## 4. Backend architecture

Located in [backend/app/](../backend/app/). FastAPI app organised by concern.

```
app/
├── main.py              # FastAPI app, lifespan startup/shutdown, CORS, routers
├── config.py            # Pydantic Settings (reads .env)
├── database.py          # SQLAlchemy engine, SessionLocal, Base, create_tables()
├── models/              # SQLAlchemy ORM models (DB tables)
│   ├── job.py           #   Job
│   ├── setting.py       #   Setting (LLM API keys)
│   └── metric.py        #   ScrapeMetric, TokenUsage
├── schemas/             # Pydantic request/response models (validation + shape)
│   ├── job.py
│   ├── setting.py
│   └── metric.py
├── routers/             # HTTP endpoints grouped by domain
│   ├── jobs.py          #   /jobs ...
│   ├── settings.py      #   /settings ...
│   └── metrics.py       #   /metrics ...
└── services/            # Business logic (not HTTP-aware)
    ├── scraper.py       #   scraping + inference + seed data
    └── scheduler.py     #   APScheduler, upsert, seeding
```

**Layering rule:** `routers` (HTTP) → `services` (logic) → `models` (data).
Schemas validate what crosses the HTTP boundary. This separation is what lets
the POC later split into true microservices (each router/service group can
become its own deployable).

### Startup sequence ([main.py](../backend/app/main.py) `lifespan`)
1. `create_tables()` — creates any missing tables from the ORM models.
2. `start_scheduler(interval_hours=24)`:
   - `seed_initial_data()` — if the `jobs` table is empty, insert 20 real seed
     jobs (so the app is never blank on first run).
   - Register the recurring scrape job with `next_run_time=None`
     (**important:** this means it does *not* run at startup; the first
     automatic run is 24h later).
3. On shutdown, the scheduler stops cleanly.

### API surface
| Method & path | Purpose |
|---------------|---------|
| `GET /jobs` | List jobs with search, filters, pagination. |
| `GET /jobs/{id}` | Single job detail. |
| `GET /jobs/filters/options` | Distinct values for filter dropdowns. |
| `POST /jobs/refresh` | Trigger an on-demand scrape (background task). |
| `GET /metrics/summary` | Dashboard KPIs + chart aggregations. |
| `GET /metrics/scrapes` | Scrape-run history. |
| `GET /metrics/tokens` | LLM token-usage history. |
| `GET /metrics/jobs-over-time` | Jobs grouped by date. |
| `GET /settings/providers` | Supported LLM providers + model lists. |
| `GET /settings` | List saved API keys (**masked**). |
| `POST /settings` | Add/update an API key. |
| `GET /settings/{key}/value` | Unmasked value (internal, for AI calls). |
| `DELETE /settings/{key}` | Remove a key. |
| `GET /health` | Liveness check. |

Interactive docs are auto-generated at **http://localhost:8000/docs**.

---

## 5. Database design

PostgreSQL 16 using the `pgvector/pgvector:pg16` image (pgVector preinstalled).
Tables are created from SQLAlchemy models on startup.

### `jobs` — the core table ([models/job.py](../backend/app/models/job.py))
| Column | Type | Notes |
|--------|------|-------|
| `id` | UUID | Primary key. |
| `title`, `department`, `category`, `education_level`, `job_type` | String | Indexed; drive search & filters. |
| `salary_range`, `location`, `vacancies` | — | Display fields. |
| `deadline`, `posted_date` | Date | Indexed; deadline drives the "expiring soon" logic. |
| `source_url`, `source_name` | String | Link back to and label of the origin portal. |
| `description`, `qualifications` | Text | Long-form content. |
| `status` | String | `active` / `expired`. |
| `content_hash` | String, **unique** | SHA-256 of `title|department|deadline`; the deduplication key. |
| `created_at`, `updated_at` | DateTime | Audit timestamps. |

> **pgVector / RAG readiness:** the image and DB support vector columns. When AI
> search is built, an `embedding vector(1536)` column is added to `jobs` (via
> migration), populated from `description`, and queried with cosine distance for
> semantic search. The column is intentionally **not** present yet to keep the
> POC lean.

### `settings` ([models/setting.py](../backend/app/models/setting.py))
Stores LLM provider API keys: `key` (unique), `value`, `provider`,
`model_name`, `label`, `is_active`. Values are masked in API responses.

### `scrape_metrics` & `token_usage` ([models/metric.py](../backend/app/models/metric.py))
- `scrape_metrics` — one row per source per scrape run: counts found/new/updated,
  status, duration, error. Powers the dashboard's refresh history. (Seeding
  writes a row with `source_name = "SEED"`, excluded from scrape KPIs.)
- `token_usage` — per-call LLM usage (provider, model, prompt/completion/total
  tokens, feature). Populated once AI features are live; the dashboard already
  reads from it (shows 0 until then).

---

## 6. Data-collection (scraping) subsystem

This is the automated engine that keeps job data current.
Code: [scraper.py](../backend/app/services/scraper.py),
[scheduler.py](../backend/app/services/scheduler.py).

### How one scrape cycle works
```
APScheduler fires (every 24h)  ── or ──  POST /jobs/refresh (manual)
            │
            ▼
   scrape_and_store()
            │
            ▼
   run_all_scrapers()                     for each source:
   ├── scrape_cbes()   ─┐                   1. httpx GET (browser headers)
   ├── scrape_gssc()    ├─▶ each returns ▶  2. BeautifulSoup parse rows/links
   ├── scrape_nhm()     │   list[dict]      3. infer department/education/type
   └── (GPSC: seed)    ─┘                   4. parse deadline & vacancies
            │                               5. compute content_hash
            ▼
   upsert_jobs(db, jobs)
   ├── hash exists?  ── yes ─▶ update status/vacancies   (no duplicate row)
   └──               ── no  ─▶ insert new Job
            │
            ▼
   write a ScrapeMetric row per source (counts, status, duration, errors)
```

### Design decisions
- **Scheduler:** APScheduler `BackgroundScheduler` with an `IntervalTrigger` of
  24 hours, timezone `Asia/Kolkata`. Runs in-process inside the backend
  container (sufficient for the POC; would move to a dedicated worker/Celery in
  production).
- **Deduplication:** the unique `content_hash` guarantees the same posting is
  never inserted twice, even across runs and sources.
- **Inference:** keyword dictionaries (`DEPT_KEYWORDS`, `EDU_KEYWORDS`) classify
  free-text postings into structured department/education/type values so they're
  filterable.
- **Resilience:** each source is wrapped in try/except; one failing portal
  records a `failed` metric but does not stop the others.
- **Seed data:** `get_seed_jobs()` returns 20 realistic postings (from real
  observed portal data) so the product is demonstrable without waiting for a
  live scrape, and so an empty database never shows a blank UI.

---

## 7. AI / Agentic layer (provisioned, not yet active)

The POC lays the **foundation** for AI features without implementing them yet:

| Building block | Status | Where |
|----------------|--------|-------|
| LLM provider + key management | ✅ Built | Settings page + `settings` table |
| Multi-provider support (OpenAI/Anthropic/Groq/Ollama) | ✅ Built | `routers/settings.py` |
| Token-usage tracking schema + dashboard metric | ✅ Built | `token_usage` table, dashboard |
| pgVector-capable database | ✅ Built | `pgvector/pgvector:pg16` image |
| Embeddings column + semantic search | 🔜 Planned | future migration on `jobs` |
| RAG pipeline + AI assistant | 🔜 Planned | future `services/ai/` |

**Planned agentic flow (future):**
```
User question (natural language)
      │
      ▼
Embed query  ──▶  pgVector similarity search on jobs.embedding
      │                      │
      │                      ▼
      │            top-K relevant jobs (context)
      ▼                      │
LLM (key from Settings) ◀────┘  prompt = question + retrieved jobs
      │
      ▼
Grounded answer  +  record TokenUsage row  ──▶  dashboard reflects spend
```
Because keys, usage tracking, and the vector-ready DB already exist, turning this
on is largely additive — no rearchitecting required.

---

## 8. Configuration & environment

- All settings come from environment variables via `.env`, read by
  [config.py](../backend/app/config.py) (`pydantic-settings`).
- Key variables: `DATABASE_URL`, `SCRAPE_INTERVAL_HOURS` (default 24),
  `SECRET_KEY`, `CORS_ORIGINS`.
- In Docker Compose, the backend's `DATABASE_URL` points at the `db` service
  hostname; for local dev it points at `localhost`.

---

## 9. Running it

```bash
# From the project root
docker compose up --build      # add -d to run detached
```
- Frontend → http://localhost:3000
- Backend API → http://localhost:8000
- API docs → http://localhost:8000/docs

Local (non-Docker) dev instructions are in the [README](../README.md).

---

## 10. From POC to production (path to microservices)

The current backend is a **modular monolith** — deliberately. Each router +
service pair (`jobs`, `settings`, `metrics`, plus the `scraper`) is already a
clean seam. The production evolution:

1. **Extract the scraper** into its own scheduled worker service (Celery/RQ +
   broker) so collection scales independently of the API.
2. **Split routers** into separate FastAPI services behind an **API gateway**
   (e.g. Kong) — Job service, User service, Search service, Analytics service.
3. **Add the AI/RAG service** consuming the pgVector store.
4. **Harden security** — encrypt stored keys, move secrets to a manager,
   real DB credentials, auth on internal endpoints.
5. **Add observability** — structured logs, metrics export, tracing.

The class/module boundaries in this POC are drawn so these steps are extractions,
not rewrites.

---

*See also: [FEATURE_GUIDE.md](FEATURE_GUIDE.md) (non-technical) and
[CHANGELOG.md](../CHANGELOG.md) (change history).*
