import logging
from datetime import date, datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy.orm import Session

from ..database import SessionLocal
from ..models.job import Job
from ..models.metric import ScrapeMetric
from ..scrapers import get_seed_jobs, run_all_scrapers

logger = logging.getLogger(__name__)
scheduler = BackgroundScheduler(timezone="Asia/Kolkata")


def upsert_jobs(db: Session, jobs: list[dict]) -> tuple[int, int]:
    """Insert new jobs / update existing ones, resiliently.

    - De-duplicates within the batch (sources can repeat a content_hash).
    - Wraps each row in a SAVEPOINT so one bad row can't abort the whole batch.
    """
    new_count = updated_count = 0
    seen: set[str] = set()

    for j in jobs:
        h = j.get("content_hash")
        if not h or h in seen:
            continue
        seen.add(h)
        try:
            with db.begin_nested():  # per-row savepoint
                existing = db.query(Job).filter(Job.content_hash == h).first()
                if existing:
                    existing.status = j.get("status", "active")
                    existing.vacancies = j.get("vacancies", existing.vacancies)
                    if j.get("deadline"):
                        existing.deadline = j["deadline"]
                    if j.get("qualifications"):
                        existing.qualifications = j["qualifications"]
                    existing.updated_at = datetime.utcnow()
                    updated_count += 1
                else:
                    db.add(Job(**j))
                    new_count += 1
        except Exception as e:  # noqa: BLE001 - skip the offending row, keep going
            logger.warning("Skipped a job row (hash=%s): %s", h, e)

    db.commit()
    return new_count, updated_count


def expire_past_deadline(db: Session) -> int:
    """Mark active jobs whose deadline has passed as expired."""
    updated = (
        db.query(Job)
        .filter(Job.status == "active", Job.deadline.isnot(None), Job.deadline < date.today())
        .update({Job.status: "expired"}, synchronize_session=False)
    )
    db.commit()
    return updated


def scrape_and_store():
    """Main scraping job — runs every 24 hours (or on manual refresh).

    Each source is committed independently so one failure never loses the others.
    """
    logger.info("Starting scrape run...")
    results = run_all_scrapers()

    for source_name, result in results.items():
        db = SessionLocal()
        try:
            jobs = result["jobs"]
            new_c, upd_c = upsert_jobs(db, jobs) if jobs else (0, 0)
            db.add(ScrapeMetric(
                source_name=source_name,
                jobs_found=len(jobs),
                jobs_new=new_c,
                jobs_updated=upd_c,
                status=result["status"],
                duration_seconds=result["duration"],
                error_message=result.get("error"),
                scraped_at=datetime.utcnow(),
            ))
            db.commit()
            logger.info("%s stored: +%d new, %d updated", source_name, new_c, upd_c)
        except Exception as e:  # noqa: BLE001
            logger.error("Failed to store %s results: %s", source_name, e)
            db.rollback()
        finally:
            db.close()

    # Keep listings trustworthy: expire anything past its deadline.
    db = SessionLocal()
    try:
        n = expire_past_deadline(db)
        if n:
            logger.info("Expired %d past-deadline jobs.", n)
    finally:
        db.close()
    logger.info("Scrape run complete.")


def seed_initial_data():
    """Seed DB with known Goa govt jobs on first run (only if empty)."""
    db = SessionLocal()
    try:
        if db.query(Job).count() == 0:
            logger.info("Seeding initial job data...")
            jobs = get_seed_jobs()
            new_c, _ = upsert_jobs(db, jobs)
            db.add(ScrapeMetric(
                source_name="SEED",
                jobs_found=len(jobs),
                jobs_new=new_c,
                jobs_updated=0,
                status="success",
                duration_seconds=0.1,
                scraped_at=datetime.utcnow(),
            ))
            db.commit()
            logger.info("Seeded %d jobs.", new_c)
    finally:
        db.close()


def start_scheduler(interval_hours: int = 24):
    seed_initial_data()
    scheduler.add_job(
        scrape_and_store,
        trigger=IntervalTrigger(hours=interval_hours),
        id="scrape_job",
        replace_existing=True,
        next_run_time=None,  # don't run immediately on start
    )
    if not scheduler.running:
        scheduler.start()
    logger.info("Scheduler started — scraping every %dh.", interval_hours)


def stop_scheduler():
    if scheduler.running:
        scheduler.shutdown(wait=False)
