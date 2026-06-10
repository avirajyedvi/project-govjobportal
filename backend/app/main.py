import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .database import create_tables
from .routers import jobs, settings as settings_router, metrics, chat
from .services.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting {settings.app_name}...")
    create_tables()
    start_scheduler(interval_hours=settings.scrape_interval_hours)
    yield
    stop_scheduler()
    logger.info("Shutdown complete.")


app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="Real-time Goa Government Jobs aggregation platform.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(jobs.router)
app.include_router(settings_router.router)
app.include_router(metrics.router)
app.include_router(chat.router)


@app.get("/health")
def health():
    return {"status": "ok", "app": settings.app_name}
