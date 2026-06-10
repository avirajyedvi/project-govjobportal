import logging

from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from .config import settings

logger = logging.getLogger(__name__)

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def create_tables():
    from .models import job, setting, metric  # noqa: F401 – registers models
    Base.metadata.create_all(bind=engine)
    _run_lightweight_migrations()


def _run_lightweight_migrations():
    """Idempotent column additions so existing databases upgrade in place
    without a migration tool (sufficient for the POC)."""
    statements = [
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS state VARCHAR(100) DEFAULT 'Goa'",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS external_id VARCHAR(200)",
        "ALTER TABLE jobs ADD COLUMN IF NOT EXISTS pdf_url VARCHAR(1000)",
        "CREATE INDEX IF NOT EXISTS ix_jobs_state ON jobs (state)",
        "CREATE INDEX IF NOT EXISTS ix_jobs_external_id ON jobs (external_id)",
    ]
    with engine.begin() as conn:
        for stmt in statements:
            try:
                conn.execute(text(stmt))
            except Exception as e:  # noqa: BLE001
                logger.warning("Migration step skipped (%s): %s", stmt, e)
