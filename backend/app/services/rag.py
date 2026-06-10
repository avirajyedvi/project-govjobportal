"""RAG (Retrieval-Augmented Generation) service for the jobs chatbot.

Pipeline shape (the real RAG flow, kept simple for the POC):

    1. RETRIEVE  — find the jobs most relevant to the user's question.
    2. AUGMENT   — build a context block from those jobs.
    3. GENERATE  — produce an answer:
                     • DEMO mode  → rule-based answer from the retrieved jobs
                       (works with zero configuration, no API key).
                     • LIVE mode  → a real LLM writes the answer, grounded in the
                       same context, when an API key is configured in Settings.
                       Token usage is recorded for the dashboard.

Retrieval is currently keyword/recency scoring over SQL. The architecture is
designed so this step can later be swapped for pgVector semantic search without
touching the rest of the pipeline.
"""
import logging
import re
from datetime import date
from typing import Optional

import httpx
from sqlalchemy import or_
from sqlalchemy.orm import Session

from ..models.job import Job
from ..models.setting import Setting
from ..models.metric import TokenUsage

logger = logging.getLogger(__name__)

TOP_K = 5

# Very small stopword list so keyword scoring focuses on meaningful terms.
_STOPWORDS = {
    "the", "a", "an", "is", "are", "for", "to", "of", "in", "on", "and", "or",
    "what", "which", "who", "how", "do", "i", "me", "my", "can", "any", "show",
    "tell", "give", "list", "jobs", "job", "goa", "government", "govt", "with",
    "there", "available", "current", "open", "apply", "applying", "deadline",
    "last", "date", "about", "please", "find", "looking", "want",
}


def _keywords(text: str) -> list[str]:
    words = re.findall(r"[a-zA-Z][a-zA-Z+.]{1,}", text.lower())
    return [w for w in words if w not in _STOPWORDS and len(w) > 2]


def retrieve_jobs(db: Session, query: str, k: int = TOP_K) -> list[Job]:
    """Find the k most relevant ACTIVE jobs for the query.

    Scoring: keyword matches across title/department/category/description, with a
    small recency tie-breaker. Falls back to most-recent active jobs if nothing
    matches. (Swap-in point for pgVector semantic search later.)
    """
    active = db.query(Job).filter(Job.status == "active").all()
    if not active:
        return []

    kws = _keywords(query)
    if not kws:
        return sorted(active, key=lambda j: j.created_at or date.min, reverse=True)[:k]

    scored: list[tuple[int, Job]] = []
    for job in active:
        haystack = " ".join(filter(None, [
            job.title, job.department, job.category, job.education_level,
            job.job_type, job.description, job.source_name,
        ])).lower()
        score = 0
        for kw in kws:
            if kw in haystack:
                score += 3 if (job.title and kw in job.title.lower()) else 1
        if score:
            scored.append((score, job))

    if not scored:
        return sorted(active, key=lambda j: j.created_at or date.min, reverse=True)[:k]

    scored.sort(key=lambda t: (t[0], t[1].created_at or date.min), reverse=True)
    return [job for _, job in scored[:k]]


def _format_job_context(jobs: list[Job]) -> str:
    lines = []
    for i, j in enumerate(jobs, 1):
        deadline = j.deadline.strftime("%d %b %Y") if j.deadline else "Not specified"
        lines.append(
            f"[{i}] {j.title} — {j.department} ({j.source_name})\n"
            f"    Type: {j.job_type or 'N/A'} | Education: {j.education_level or 'N/A'} | "
            f"Vacancies: {j.vacancies or 'N/A'} | Deadline: {deadline}\n"
            f"    {(j.description or '').strip()[:240]}"
        )
    return "\n".join(lines)


def _job_brief(j: Job) -> dict:
    return {
        "id": str(j.id),
        "title": j.title,
        "department": j.department,
        "source_name": j.source_name,
        "deadline": j.deadline.isoformat() if j.deadline else None,
        "vacancies": j.vacancies,
    }


# --------------------------------------------------------------------------- #
# DEMO mode — rule-based answer generated from retrieved jobs (no API key).
# --------------------------------------------------------------------------- #
def _demo_answer(query: str, jobs: list[Job]) -> str:
    if not jobs:
        return ("I couldn't find any active jobs matching that. Try asking about a "
                "department (e.g. Health, Police, Education), an education level "
                "(10th, 12th, Graduate), or a job type (Regular, Contract, Deputation).")

    q = query.lower()
    intro = f"I found {len(jobs)} relevant opening{'s' if len(jobs) > 1 else ''}"

    # Deadline-focused question?
    if any(w in q for w in ("deadline", "last date", "closing", "when", "expire")):
        parts = [f"{intro} and their deadlines:"]
        for j in jobs:
            d = j.deadline.strftime("%d %B %Y") if j.deadline else "not specified"
            parts.append(f"• **{j.title}** ({j.department}) — apply by **{d}**")
        parts.append("\nOpen any card on the Jobs page for full details and the official link.")
        return "\n".join(parts)

    # Eligibility / education question?
    if any(w in q for w in ("eligible", "eligibility", "qualif", "education", "10th", "12th", "graduate")):
        parts = [f"{intro}. Here's the education each one expects:"]
        for j in jobs:
            parts.append(f"• **{j.title}** ({j.department}) — {j.education_level or 'see notification'}; "
                         f"{j.vacancies or 'N/A'} vacancies")
        parts.append("\nAlways confirm exact eligibility in the official notification before applying.")
        return "\n".join(parts)

    # Default: summarize the matches.
    parts = [f"{intro} for you:"]
    for j in jobs:
        d = j.deadline.strftime("%d %b %Y") if j.deadline else "N/A"
        parts.append(f"• **{j.title}** — {j.department} ({j.source_name}). "
                     f"{j.job_type or ''}, {j.vacancies or 'N/A'} vacancies, deadline {d}.")
    parts.append("\nWant details on any of these? Ask about eligibility, deadlines, or how to apply.")
    return "\n".join(parts)


# --------------------------------------------------------------------------- #
# LIVE mode — call a configured LLM, grounded in the retrieved jobs.
# --------------------------------------------------------------------------- #
SYSTEM_PROMPT = (
    "You are GoaJobs Assistant, a helpful guide for Goa government job seekers. "
    "Answer ONLY using the job listings provided in the context. If the context "
    "doesn't contain the answer, say so and suggest what to search instead. Be "
    "concise, friendly, and format with short bullet points. Never invent jobs, "
    "deadlines, or eligibility details."
)


def _get_active_llm(db: Session) -> Optional[Setting]:
    """Pick a usable LLM key from Settings (prefers OpenAI/Anthropic/Groq —
    providers we can call over HTTP from the container)."""
    settings = (
        db.query(Setting)
        .filter(Setting.is_active == True, Setting.value.isnot(None))  # noqa: E712
        .all()
    )
    preferred = ("openai", "anthropic", "groq")
    settings.sort(key=lambda s: preferred.index(s.provider) if s.provider in preferred else 99)
    for s in settings:
        if s.provider in preferred and s.value:
            return s
    return None


def _record_tokens(db: Session, provider: str, model: str, usage: dict):
    try:
        db.add(TokenUsage(
            provider=provider,
            model=model,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            total_tokens=usage.get("total_tokens", 0),
            feature="chatbot",
        ))
        db.commit()
    except Exception as e:  # noqa: BLE001
        logger.warning("Failed to record token usage: %s", e)
        db.rollback()


def _call_llm(setting: Setting, context: str, query: str) -> tuple[str, dict]:
    """Return (answer_text, usage_dict). Raises on failure so the caller can
    fall back to demo mode."""
    user_msg = f"Context (available Goa government jobs):\n{context}\n\nQuestion: {query}"
    provider = setting.provider
    model = setting.model_name or ""
    timeout = 30

    if provider == "openai":
        model = model or "gpt-4o-mini"
        r = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {setting.value}"},
            json={"model": model, "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg}], "temperature": 0.3},
            timeout=timeout,
        )
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"], data.get("usage", {})

    if provider == "groq":
        model = model or "llama3-8b-8192"
        r = httpx.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={"Authorization": f"Bearer {setting.value}"},
            json={"model": model, "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_msg}], "temperature": 0.3},
            timeout=timeout,
        )
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"], data.get("usage", {})

    if provider == "anthropic":
        model = model or "claude-haiku-4-5-20251001"
        r = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": setting.value, "anthropic-version": "2023-06-01"},
            json={"model": model, "max_tokens": 1024, "system": SYSTEM_PROMPT,
                  "messages": [{"role": "user", "content": user_msg}]},
            timeout=timeout,
        )
        r.raise_for_status()
        data = r.json()
        text = "".join(block.get("text", "") for block in data.get("content", []))
        u = data.get("usage", {})
        usage = {
            "prompt_tokens": u.get("input_tokens", 0),
            "completion_tokens": u.get("output_tokens", 0),
            "total_tokens": u.get("input_tokens", 0) + u.get("output_tokens", 0),
        }
        return text, usage

    raise ValueError(f"Unsupported provider for chat: {provider}")


def answer_query(db: Session, query: str) -> dict:
    """Full RAG pipeline. Returns {answer, mode, model, sources, suggestions}."""
    jobs = retrieve_jobs(db, query)
    sources = [_job_brief(j) for j in jobs]
    suggestions = [
        "Which jobs are closing soon?",
        "Show health department jobs",
        "What can I apply for with a 12th pass?",
    ]

    llm = _get_active_llm(db)
    if llm and jobs:
        try:
            context = _format_job_context(jobs)
            text, usage = _call_llm(llm, context, query)
            if usage:
                _record_tokens(db, llm.provider, llm.model_name or "", usage)
            return {
                "answer": text.strip(),
                "mode": "live",
                "model": f"{llm.provider}/{llm.model_name or 'default'}",
                "sources": sources,
                "suggestions": suggestions,
            }
        except Exception as e:  # noqa: BLE001 - gracefully fall back
            logger.warning("LLM call failed, falling back to demo mode: %s", e)

    return {
        "answer": _demo_answer(query, jobs),
        "mode": "demo",
        "model": None,
        "sources": sources,
        "suggestions": suggestions,
    }
