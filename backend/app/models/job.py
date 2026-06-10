import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Date, DateTime, Text, Boolean
from sqlalchemy.dialects.postgresql import UUID
from ..database import Base


class Job(Base):
    __tablename__ = "jobs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title = Column(String(500), nullable=False, index=True)
    department = Column(String(300), nullable=False, index=True)
    category = Column(String(200), index=True)
    education_level = Column(String(200), index=True)
    job_type = Column(String(100), index=True)  # Regular, Contract, Deputation
    salary_range = Column(String(200))
    location = Column(String(200), default="Goa")
    state = Column(String(100), default="Goa", index=True)  # multi-state ready
    vacancies = Column(Integer, default=1)
    deadline = Column(Date, index=True)
    posted_date = Column(Date, index=True)
    source_url = Column(String(1000))
    source_name = Column(String(100), index=True)  # CBES, GPSC, GSSC, NHM
    external_id = Column(String(200), index=True)  # source's own advertisement id
    pdf_url = Column(String(1000))  # official notification PDF, when available
    description = Column(Text)
    qualifications = Column(Text)
    status = Column(String(50), default="active", index=True)  # active, expired
    content_hash = Column(String(64), unique=True, index=True)
    # pgVector column added via raw SQL in create_tables if needed
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
