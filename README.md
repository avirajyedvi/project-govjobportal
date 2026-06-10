# GoaJobs Platform — POC

Real-time Goa Government Jobs aggregation platform. Microservice-based, Python backend, React frontend, PostgreSQL + pgVector.

## 📚 Documentation

| Document | Audience | Purpose |
|----------|----------|---------|
| [Feature Guide](docs/FEATURE_GUIDE.md) | Clients / end users | Plain-language tour of what the app does. |
| [Technical Architecture](docs/TECHNICAL_ARCHITECTURE.md) | Engineers | How frontend, backend, database & scraping work. |
| [Changelog](CHANGELOG.md) | Everyone | Record of every change, release by release. |

## Quick Start (Docker)

```bash
# Copy env file
cp .env.example .env

# Start everything
docker compose up --build
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Quick Start (Local Dev)

### Backend

```bash
cd backend
pip install -r requirements.txt

# Ensure PostgreSQL is running with pgVector extension
# Update DATABASE_URL in .env

uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
cd frontend
npm install
npm run dev
# Runs on http://localhost:5173
```

## Architecture

| Layer | Tech |
|-------|------|
| Backend | Python 3.12 + FastAPI |
| Database | PostgreSQL 16 + pgVector |
| Scraping | httpx + BeautifulSoup4 |
| Scheduling | APScheduler (24h interval) |
| Frontend | React 18 + Vite + TypeScript |
| Styling | TailwindCSS |
| Charts | Recharts |

## Data Sources

| Source | URL | Refresh |
|--------|-----|---------|
| CBES | cbes.goa.gov.in/advertisement | 24h |
| GPSC | gpsc.goa.gov.in/advertisements | 24h |
| GSSC | gssc.goa.gov.in | 24h |
| NHM Goa | nhm.goa.gov.in/vacancies | 24h |

On first boot, 20 seed jobs from real Goa government portals are loaded automatically.

## API Endpoints

```
GET  /jobs                    List jobs with filters
GET  /jobs/{id}               Job detail
GET  /jobs/filters/options    Filter dropdown values
POST /jobs/refresh            Trigger manual scrape
GET  /metrics/summary         Dashboard data
GET  /metrics/scrapes         Scrape history
GET  /settings                List API keys (masked)
POST /settings                Add/update API key
DELETE /settings/{key}        Remove key
GET  /health                  Health check
```

## pgVector / RAG

The `jobs` table is ready for vector embeddings. To enable:
1. Add `embedding vector(1536)` column via migration
2. Configure an OpenAI or Anthropic key in Settings
3. Embed job descriptions and enable semantic search
