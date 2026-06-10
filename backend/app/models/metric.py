import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from ..database import Base


class ScrapeMetric(Base):
    __tablename__ = "scrape_metrics"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    source_name = Column(String(100), nullable=False, index=True)
    jobs_found = Column(Integer, default=0)
    jobs_new = Column(Integer, default=0)
    jobs_updated = Column(Integer, default=0)
    status = Column(String(50), default="success")  # success, failed, partial
    duration_seconds = Column(Float, default=0.0)
    error_message = Column(Text)
    scraped_at = Column(DateTime, default=datetime.utcnow, index=True)


class TokenUsage(Base):
    __tablename__ = "token_usage"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    provider = Column(String(100), index=True)
    model = Column(String(200))
    prompt_tokens = Column(Integer, default=0)
    completion_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    feature = Column(String(100))   # recommendation, summary, search
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
