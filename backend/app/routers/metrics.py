from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..database import get_db
from ..models.job import Job
from ..models.metric import ScrapeMetric, TokenUsage
from ..schemas.metric import DashboardSummary, ScrapeMetricResponse, TokenUsageResponse

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/summary", response_model=DashboardSummary)
def get_summary(db: Session = Depends(get_db)):
    total_jobs = db.query(Job).count()
    active_jobs = db.query(Job).filter(Job.status == "active").count()
    expired_jobs = db.query(Job).filter(Job.status == "expired").count()

    # Jobs by source
    by_source = dict(
        db.query(Job.source_name, func.count(Job.id))
        .group_by(Job.source_name)
        .all()
    )

    # Jobs by department
    by_dept = dict(
        db.query(Job.department, func.count(Job.id))
        .group_by(Job.department)
        .order_by(func.count(Job.id).desc())
        .limit(10)
        .all()
    )

    # Jobs by type
    by_type = dict(
        db.query(Job.job_type, func.count(Job.id))
        .group_by(Job.job_type)
        .all()
    )

    # Last scrape
    last_scrape_row = (
        db.query(ScrapeMetric.scraped_at)
        .filter(ScrapeMetric.source_name != "SEED")
        .order_by(ScrapeMetric.scraped_at.desc())
        .first()
    )
    last_scrape = last_scrape_row[0] if last_scrape_row else None

    total_scrapes = db.query(ScrapeMetric).filter(ScrapeMetric.source_name != "SEED").count()

    total_tokens = db.query(func.sum(TokenUsage.total_tokens)).scalar() or 0

    recent_scrapes = (
        db.query(ScrapeMetric)
        .order_by(ScrapeMetric.scraped_at.desc())
        .limit(10)
        .all()
    )

    return DashboardSummary(
        total_jobs=total_jobs,
        active_jobs=active_jobs,
        expired_jobs=expired_jobs,
        jobs_by_source=by_source,
        jobs_by_department=by_dept,
        jobs_by_type=by_type,
        last_scrape=last_scrape,
        total_scrapes=total_scrapes,
        total_tokens_used=total_tokens,
        recent_scrapes=recent_scrapes,
    )


@router.get("/scrapes", response_model=list[ScrapeMetricResponse])
def get_scrape_history(limit: int = 50, db: Session = Depends(get_db)):
    return (
        db.query(ScrapeMetric)
        .order_by(ScrapeMetric.scraped_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/tokens", response_model=list[TokenUsageResponse])
def get_token_usage(limit: int = 100, db: Session = Depends(get_db)):
    return (
        db.query(TokenUsage)
        .order_by(TokenUsage.created_at.desc())
        .limit(limit)
        .all()
    )


@router.get("/jobs-over-time")
def jobs_over_time(db: Session = Depends(get_db)):
    rows = (
        db.query(
            func.date(Job.created_at).label("date"),
            func.count(Job.id).label("count"),
        )
        .group_by(func.date(Job.created_at))
        .order_by(func.date(Job.created_at))
        .all()
    )
    return [{"date": str(r.date), "count": r.count} for r in rows]
