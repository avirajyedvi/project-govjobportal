"""GSSC — Goa Staff Selection Commission.

The homepage only has navigation links, so we target the dedicated
advertisements page (page_id=1079). We collect links that point to
advertisement/recruitment notices (often PDFs) and turn each into a job.
"""
import logging
from datetime import date

from bs4 import BeautifulSoup

from .base import BaseSource, ScrapedJob
from .fetcher import HtmlFetcher
from .inference import (
    infer_category, infer_education, infer_job_type, parse_deadline,
    stable_hash,
)

logger = logging.getLogger(__name__)
BASE = "https://gssc.goa.gov.in"
AD_KEYWORDS = ("recruit", "advertis", "vacancy", "post", "appoint", "notification", "exam")


class GSSCSource(BaseSource):
    name = "GSSC"
    state = "Goa"
    URL = f"{BASE}/?page_id=1079"

    def __init__(self, limit: int = 25):
        self.fetcher = HtmlFetcher()
        self.limit = limit

    def fetch(self) -> list[ScrapedJob]:
        html = self.fetcher.get(self.URL)
        soup = BeautifulSoup(html, "lxml")
        jobs: list[ScrapedJob] = []
        seen_titles: set[str] = set()

        # Prefer the main content area to avoid header/footer nav noise.
        scope = soup.select_one("#content, .content, main, article") or soup
        for link in scope.find_all("a", href=True):
            text = link.get_text(" ", strip=True)
            href = link.get("href", "")
            if not text or len(text) < 10:
                continue
            low = text.lower()
            if not any(kw in low for kw in AD_KEYWORDS):
                continue
            # Skip generic nav items.
            if low in ("advertisements", "recruitment", "notifications"):
                continue
            if text in seen_titles:
                continue
            seen_titles.add(text)

            source_url = href if href.startswith("http") else f"{BASE}/{href.lstrip('/')}"
            is_pdf = source_url.lower().endswith(".pdf")
            parent_text = link.find_parent().get_text(" ", strip=True) if link.find_parent() else text
            deadline = parse_deadline(parent_text)

            title = text[:500]
            jobs.append(ScrapedJob(
                title=title,
                department=infer_category(title).replace(" / ", " & ") or "General Administration",
                source_name=self.name,
                state=self.state,
                content_hash=stable_hash(self.name, external_id=source_url,
                                         title=title),
                category=infer_category(title),
                education_level=infer_education(title),
                job_type=infer_job_type(title),
                deadline=deadline,
                posted_date=date.today(),
                source_url=source_url,
                pdf_url=source_url if is_pdf else None,
                description=parent_text[:1000],
                status="active",
            ))
            if len(jobs) >= self.limit:
                break

        return jobs
