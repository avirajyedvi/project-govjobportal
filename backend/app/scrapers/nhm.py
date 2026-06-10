"""NHM Goa — nhm.goa.gov.in/vacancies.

A server-rendered index of vacancy notices whose details live in linked PDFs.
We capture each notice and (best-effort) extract the PDF text to enrich the
description and infer fields.
"""
import logging
from datetime import date

from bs4 import BeautifulSoup

from .base import BaseSource, ScrapedJob
from .fetcher import HtmlFetcher, PdfExtractor
from .inference import (
    infer_education, infer_job_type, parse_deadline, parse_vacancies,
    stable_hash,
)

logger = logging.getLogger(__name__)
BASE = "https://nhm.goa.gov.in"


class NHMSource(BaseSource):
    name = "NHM"
    state = "Goa"
    URL = f"{BASE}/vacancies/"

    def __init__(self, limit: int = 20, parse_pdfs: bool = True, max_pdfs: int = 10):
        self.fetcher = HtmlFetcher()
        self.pdf = PdfExtractor()
        self.limit = limit
        self.parse_pdfs = parse_pdfs
        self.max_pdfs = max_pdfs

    def fetch(self) -> list[ScrapedJob]:
        html = self.fetcher.get(self.URL)
        soup = BeautifulSoup(html, "lxml")
        jobs: list[ScrapedJob] = []
        seen: set[str] = set()
        pdfs_parsed = 0

        scope = soup.select_one(".entry-content, #content, main, article") or soup
        for link in scope.find_all("a", href=True):
            text = link.get_text(" ", strip=True)
            href = link.get("href", "")
            if not text or len(text) < 8 or not href:
                continue
            source_url = href if href.startswith("http") else f"{BASE}/{href.lstrip('/')}"
            is_pdf = source_url.lower().endswith(".pdf")
            # NHM listings are overwhelmingly PDF notices; keep those.
            if not is_pdf:
                continue
            if source_url in seen:
                continue
            seen.add(source_url)

            title = text[:500]
            description = text
            deadline = parse_deadline(text)

            if self.parse_pdfs and pdfs_parsed < self.max_pdfs:
                pdf_text = self.pdf.extract_text(source_url)
                pdfs_parsed += 1
                if pdf_text:
                    description = pdf_text
                    if not deadline:
                        deadline = parse_deadline(pdf_text)

            jobs.append(ScrapedJob(
                title=title,
                department="Health & Family Welfare",
                source_name=self.name,
                state=self.state,
                content_hash=stable_hash(self.name, external_id=source_url,
                                         title=title),
                category="Medical / Paramedical",
                education_level=infer_education(f"{title} {description}"),
                job_type=infer_job_type(f"{title} {description}"),
                vacancies=parse_vacancies(description),
                deadline=deadline,
                posted_date=date.today(),
                source_url=source_url,
                pdf_url=source_url if is_pdf else None,
                description=description[:1000],
                status="active",
            ))
            if len(jobs) >= self.limit:
                break

        return jobs
