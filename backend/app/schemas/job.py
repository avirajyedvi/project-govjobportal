from pydantic import BaseModel
from typing import Optional
from datetime import date, datetime
from uuid import UUID


class JobBase(BaseModel):
    title: str
    department: str
    category: Optional[str] = None
    education_level: Optional[str] = None
    job_type: Optional[str] = None
    salary_range: Optional[str] = None
    location: Optional[str] = "Goa"
    state: Optional[str] = "Goa"
    vacancies: Optional[int] = 1
    deadline: Optional[date] = None
    posted_date: Optional[date] = None
    source_url: Optional[str] = None
    source_name: Optional[str] = None
    external_id: Optional[str] = None
    pdf_url: Optional[str] = None
    description: Optional[str] = None
    qualifications: Optional[str] = None
    status: Optional[str] = "active"


class JobCreate(JobBase):
    content_hash: str


class JobResponse(JobBase):
    id: UUID
    content_hash: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class JobListResponse(BaseModel):
    items: list[JobResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
