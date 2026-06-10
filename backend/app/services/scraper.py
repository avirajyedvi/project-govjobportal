"""Backwards-compatible shim.

The scraping logic now lives in the pluggable `app.scrapers` package. This module
re-exports the public API so any older imports keep working.
"""
from ..scrapers import get_seed_jobs, run_all_scrapers  # noqa: F401

__all__ = ["run_all_scrapers", "get_seed_jobs"]
