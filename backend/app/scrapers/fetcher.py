"""Resilient fetching utilities shared by all sources.

- `HtmlFetcher`  — GET a page as text with retries, timeout and backoff.
- `PdfExtractor` — download a PDF and extract its text (best-effort).

Keeping these here means every source gets the same polite, robust network
behaviour (realistic headers, retries) without duplicating it.
"""
import io
import logging
import time

import httpx

logger = logging.getLogger(__name__)

DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}


class HtmlFetcher:
    def __init__(self, headers: dict | None = None, timeout: int = 30,
                 retries: int = 3, backoff: float = 1.5):
        self.headers = headers or DEFAULT_HEADERS
        self.timeout = timeout
        self.retries = retries
        self.backoff = backoff

    def get(self, url: str) -> str:
        """Return page text, retrying transient failures with backoff."""
        last_exc: Exception | None = None
        for attempt in range(self.retries):
            try:
                resp = httpx.get(
                    url, headers=self.headers, timeout=self.timeout,
                    follow_redirects=True,
                )
                resp.raise_for_status()
                return resp.text
            except Exception as e:  # noqa: BLE001 - retry on any network error
                last_exc = e
                wait = self.backoff ** attempt
                logger.warning("Fetch attempt %d/%d failed for %s: %s",
                               attempt + 1, self.retries, url, e)
                if attempt < self.retries - 1:
                    time.sleep(wait)
        raise last_exc  # type: ignore[misc]


class PdfExtractor:
    """Download and extract text from a PDF. Returns '' on any failure so a bad
    PDF never breaks a scrape run."""

    def __init__(self, timeout: int = 45, max_pages: int = 5, max_chars: int = 4000):
        self.timeout = timeout
        self.max_pages = max_pages
        self.max_chars = max_chars

    def extract_text(self, url: str) -> str:
        try:
            resp = httpx.get(url, headers=DEFAULT_HEADERS, timeout=self.timeout,
                             follow_redirects=True)
            resp.raise_for_status()
            from pypdf import PdfReader

            reader = PdfReader(io.BytesIO(resp.content))
            chunks = []
            for page in reader.pages[: self.max_pages]:
                chunks.append(page.extract_text() or "")
            text = "\n".join(chunks).strip()
            return text[: self.max_chars]
        except Exception as e:  # noqa: BLE001
            logger.warning("PDF extract failed for %s: %s", url, e)
            return ""
