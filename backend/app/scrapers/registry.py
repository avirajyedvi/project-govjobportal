"""Source registry + orchestrator.

To add a new portal: implement a `BaseSource` subclass and add an instance to
`SOURCES`. The orchestrator runs each source in isolation — a failing source is
recorded as `failed` and never affects the others.
"""
import logging
import time

from .cbes import CBESSource
from .gssc import GSSCSource
from .nhm import NHMSource

logger = logging.getLogger(__name__)

# Registered sources. Set a source's `enabled = False` to skip it for now.
SOURCES = [
    CBESSource(),
    GSSCSource(),
    NHMSource(),
    # GPSC: portal lists ads on a separate sub-page and needs a dedicated
    # parser — tracked as a follow-up; seed data covers GPSC for now.
]


def run_all_scrapers() -> dict:
    """Run every enabled source. Returns
    {source_name: {jobs: list[dict], status, duration, error}}."""
    results: dict = {}
    for src in SOURCES:
        if not getattr(src, "enabled", True):
            continue
        start = time.time()
        try:
            scraped = src.fetch()
            results[src.name] = {
                "jobs": [j.to_dict() for j in scraped],
                "status": "success" if scraped else "partial",
                "duration": round(time.time() - start, 2),
                "error": None,
            }
        except Exception as e:  # noqa: BLE001 - isolate per-source failures
            results[src.name] = {
                "jobs": [],
                "status": "failed",
                "duration": round(time.time() - start, 2),
                "error": str(e),
            }
        r = results[src.name]
        logger.info("%s: %d jobs, %ss, %s", src.name, len(r["jobs"]),
                    r["duration"], r["status"])
    return results
