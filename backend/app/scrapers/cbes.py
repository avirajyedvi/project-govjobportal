"""CBES — cbes.goa.gov.in/advertisement.

Goa's central recruitment portal, serving many departments. The page is a
server-rendered HTML table:

    Sr.No | Department | Post Name | Max Age | Vacancy | Last Date | View

Each row's "View" link carries a stable ?id=... advertisement identifier, which
we use as the deduplication key and detail-page URL.
"""
import logging
import re
from datetime import date

from bs4 import BeautifulSoup

from .base import BaseSource, ScrapedJob
from .fetcher import HtmlFetcher
from .inference import (
    clean_department, infer_category, infer_education, infer_job_type,
    parse_deadline, parse_vacancies, stable_hash,
)

logger = logging.getLogger(__name__)
BASE = "https://cbes.goa.gov.in"


class CBESSource(BaseSource):
    name = "CBES"
    state = "Goa"
    URL = f"{BASE}/advertisement"

    def __init__(self, fetch_details: bool = True, max_details: int = 15):
        self.fetcher = HtmlFetcher()
        self.fetch_details = fetch_details
        self.max_details = max_details

    def fetch(self) -> list[ScrapedJob]:
        html = self.fetcher.get(self.URL)
        soup = BeautifulSoup(html, "lxml")
        jobs: list[ScrapedJob] = []

        for row in soup.select("table tr"):
            cells = row.find_all("td")
            if len(cells) < 6:  # need the full set of columns
                continue

            department_raw = cells[1].get_text(" ", strip=True)
            post_raw = cells[2].get_text(" ", strip=True)
            max_age = cells[3].get_text(" ", strip=True)
            vacancy_txt = cells[4].get_text(" ", strip=True)
            last_date_txt = cells[5].get_text(" ", strip=True)

            # Skip header / empty rows.
            if not post_raw or post_raw.lower() in ("post name", "post", "particulars"):
                continue

            # "Scientific Officer, by Transfer on Deputation" -> title + type hint
            title = re.split(r",|\bby\b", post_raw, maxsplit=1)[0].strip()
            if not title:
                continue

            link = row.find("a", href=True)
            href = link["href"] if link else self.URL
            if href and not href.startswith("http"):
                href = BASE + (href if href.startswith("/") else "/" + href)

            ext_id = None
            m = re.search(r"id=([0-9a-fA-F]+)", href)
            if m:
                ext_id = m.group(1)

            department = clean_department(department_raw)
            full_text = f"{department_raw} {post_raw}"
            deadline = parse_deadline(last_date_txt)

            description = (
                f"{post_raw}. Department: {department}. "
                f"Maximum age: {max_age}. Vacancy: {vacancy_txt}. "
                f"Last date to apply: {last_date_txt}."
            )

            qualifications = None
            if self.fetch_details and ext_id and len(jobs) < self.max_details:
                detail = self._fetch_detail(href)
                if detail:
                    qualifications = detail

            jobs.append(ScrapedJob(
                title=title[:500],
                department=department or "General Administration",
                source_name=self.name,
                state=self.state,
                content_hash=stable_hash(self.name, external_id=ext_id,
                                         title=title, department=department,
                                         deadline=deadline),
                category=infer_category(full_text),
                education_level=infer_education(full_text),
                job_type=infer_job_type(post_raw),
                vacancies=parse_vacancies(vacancy_txt),
                deadline=deadline,
                posted_date=date.today(),
                source_url=href,
                external_id=ext_id,
                description=description[:1000],
                qualifications=qualifications,
                status="active",
            ))

        return jobs

    def _fetch_detail(self, url: str) -> str | None:
        """Best-effort: pull readable text from a job's detail page."""
        try:
            html = self.fetcher.get(url)
            soup = BeautifulSoup(html, "lxml")
            main = soup.select_one("main, .content, .container, article") or soup.body
            if not main:
                return None
            text = main.get_text(" ", strip=True)
            return text[:1500] if text else None
        except Exception as e:  # noqa: BLE001
            logger.warning("CBES detail fetch failed for %s: %s", url, e)
            return None
