"""Pluggable scraping package.

Public API:
    run_all_scrapers() -> dict   # run every registered source in isolation
    get_seed_jobs()    -> list   # realistic first-boot seed data
    SOURCES                      # the registered source instances
"""
from .registry import SOURCES, run_all_scrapers
from .seed import get_seed_jobs

__all__ = ["SOURCES", "run_all_scrapers", "get_seed_jobs"]
