from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from uuid import UUID


class ScrapeMetricResponse(BaseModel):
    id: UUID
    source_name: str
    jobs_found: int
    jobs_new: int
    jobs_updated: int
    status: str
    duration_seconds: float
    error_message: Optional[str]
    scraped_at: datetime

    class Config:
        from_attributes = True


class TokenUsageResponse(BaseModel):
    id: UUID
    provider: str
    model: str
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    feature: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class DashboardSummary(BaseModel):
    total_jobs: int
    active_jobs: int
    expired_jobs: int
    jobs_by_source: dict
    jobs_by_department: dict
    jobs_by_type: dict
    last_scrape: Optional[datetime]
    total_scrapes: int
    total_tokens_used: int
    recent_scrapes: list[ScrapeMetricResponse]
