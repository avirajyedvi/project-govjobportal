"""Core abstractions for the pluggable scraping system.

Every job source (CBES, GSSC, NHM, ...) is a `BaseSource` subclass that returns
a list of `ScrapedJob`. The orchestrator (`registry.run_all_scrapers`) runs each
source in isolation so one failing site never affects the others.
"""
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict, field
from datetime import date
from typing import Optional


@dataclass
class ScrapedJob:
    """A normalized job posting. Field names mirror the `jobs` table columns,
    so `to_dict()` can be passed straight into the Job model."""

    title: str
    department: str
    source_name: str
    content_hash: str
    category: Optional[str] = None
    education_level: Optional[str] = None
    job_type: Optional[str] = None
    salary_range: Optional[str] = None
    location: str = "Goa"
    state: str = "Goa"
    vacancies: int = 1
    deadline: Optional[date] = None
    posted_date: Optional[date] = None
    source_url: Optional[str] = None
    external_id: Optional[str] = None
    pdf_url: Optional[str] = None
    description: Optional[str] = None
    qualifications: Optional[str] = None
    status: str = "active"

    def to_dict(self) -> dict:
        return asdict(self)


class BaseSource(ABC):
    """Base class for a single government job portal.

    Subclasses set `name`/`state` and implement `fetch()`. Set `enabled = False`
    to register a source without running it yet (e.g. one still being built).
    """

    name: str = "BASE"
    state: str = "Goa"
    enabled: bool = True

    @abstractmethod
    def fetch(self) -> list[ScrapedJob]:
        """Return the current job postings for this source.

        Implementations should be defensive (skip malformed rows) but may raise;
        the orchestrator catches exceptions and records a failed metric.
        """
        raise NotImplementedError
