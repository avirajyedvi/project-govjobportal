import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from ..database import get_db
from ..models.job import Job
from ..schemas.job import JobResponse, JobListResponse
from ..services.scheduler import scrape_and_store

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.get("", response_model=JobListResponse)
def list_jobs(
    search: Optional[str] = Query(None),
    department: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    education_level: Optional[str] = Query(None),
    job_type: Optional[str] = Query(None),
    source_name: Optional[str] = Query(None),
    status: Optional[str] = Query("active"),
    page: int = Query(1, ge=1),
    page_size: int = Query(12, ge=1, le=100),
    db: Session = Depends(get_db),
):
    q = db.query(Job)

    if status:
        q = q.filter(Job.status == status)
    if department:
        q = q.filter(Job.department.ilike(f"%{department}%"))
    if category:
        q = q.filter(Job.category.ilike(f"%{category}%"))
    if education_level:
        q = q.filter(Job.education_level == education_level)
    if job_type:
        q = q.filter(Job.job_type == job_type)
    if source_name:
        q = q.filter(Job.source_name == source_name)
    if search:
        q = q.filter(
            or_(
                Job.title.ilike(f"%{search}%"),
                Job.department.ilike(f"%{search}%"),
                Job.description.ilike(f"%{search}%"),
            )
        )

    total = q.count()
    items = (
        q.order_by(Job.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return JobListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=math.ceil(total / page_size) if total else 0,
    )


@router.get("/filters/options")
def get_filter_options(db: Session = Depends(get_db)):
    """Return distinct values for all filterable fields."""
    departments = [r[0] for r in db.query(func.distinct(Job.department)).filter(Job.department.isnot(None)).all()]
    categories = [r[0] for r in db.query(func.distinct(Job.category)).filter(Job.category.isnot(None)).all()]
    edu_levels = [r[0] for r in db.query(func.distinct(Job.education_level)).filter(Job.education_level.isnot(None)).all()]
    job_types = [r[0] for r in db.query(func.distinct(Job.job_type)).filter(Job.job_type.isnot(None)).all()]
    sources = [r[0] for r in db.query(func.distinct(Job.source_name)).filter(Job.source_name.isnot(None)).all()]

    return {
        "departments": sorted(departments),
        "categories": sorted(categories),
        "education_levels": sorted(edu_levels),
        "job_types": sorted(job_types),
        "sources": sorted(sources),
    }


@router.get("/{job_id}", response_model=JobResponse)
def get_job(job_id: str, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job


@router.post("/refresh")
def trigger_refresh(background_tasks: BackgroundTasks):
    """Manually trigger a scrape run in the background."""
    background_tasks.add_task(scrape_and_store)
    return {"message": "Scrape job triggered. Data will be updated shortly."}
