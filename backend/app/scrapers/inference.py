"""Text-inference helpers: classify free-text postings into structured fields
(department / education / job type), parse deadlines & vacancy counts, and build
a stable deduplication hash.
"""
import hashlib
import re
from datetime import date
from typing import Optional

DEPT_KEYWORDS = {
    "Environment": ["environment", "climate", "ecology", "forest"],
    "Health": ["health", "medical", "nhm", "hospital", "doctor", "nurse", "mbbs"],
    "Education": ["teacher", "school", "education", "college", "lecturer", "professor"],
    "Police": ["police", "constable", "inspector", "security"],
    "Revenue": ["revenue", "talathi", "mamlatdar", "finance", "accounts", "accountant"],
    "PWD": ["engineer", "pwd", "public works", "civil", "electrical", "mechanical"],
    "IT": ["software", "computer", "data", "information technology", "technical"],
    "Agriculture": ["agriculture", "horticulture", "farm", "soil"],
    "Tourism": ["tourism", "travel", "hospitality"],
    "Panchayat": ["panchayat", "village", "gram", "municipal"],
    "Administration": ["clerk", "stenographer", "typist", "ldc", "udc", "aval karkun", "assistant"],
}

EDU_KEYWORDS = {
    "10th (SSC)": ["10th", "ssc", "matriculation", "class x"],
    "12th (HSC)": ["12th", "hsc", "higher secondary", "class xii", "intermediate"],
    "Graduate": ["degree", "bachelor", "b.a", "b.sc", "b.com", "b.tech", "graduation"],
    "Post Graduate": ["post graduate", "master", "m.a", "m.sc", "m.com", "mba", "mtech"],
    "Professional": ["mbbs", "llb", "icai", "engineer", "phd", "doctorate"],
}

# Coarse job-family buckets for the "category" facet.
CATEGORY_KEYWORDS = {
    "Medical / Paramedical": ["doctor", "nurse", "mbbs", "pharmacist", "medical", "health", "lab tech"],
    "Technical / Engineering": ["engineer", "technical", "scientific", "officer (tech", "it ", "software", "environmental"],
    "Teaching / Education": ["teacher", "lecturer", "professor", "principal"],
    "Police / Security": ["police", "constable", "inspector", "security", "dsp"],
    "Administrative / Clerical": ["clerk", "stenographer", "typist", "ldc", "udc", "accountant", "secretary", "talathi"],
}


def stable_hash(source_name: str, external_id: Optional[str] = None,
                title: str = "", department: str = "",
                deadline: Optional[object] = None) -> str:
    """Deduplication key. Prefer the source's own advertisement id (stable across
    runs even if the title/date text changes); otherwise fall back to the
    title+department+deadline triple."""
    if external_id:
        raw = f"{source_name}|{external_id}"
    else:
        raw = f"{source_name}|{title.lower().strip()}|{department.lower().strip()}|{deadline or ''}"
    return hashlib.sha256(raw.encode()).hexdigest()


def infer_department(text: str) -> str:
    t = text.lower()
    for dept, kws in DEPT_KEYWORDS.items():
        if any(kw in t for kw in kws):
            return dept
    return "General Administration"


def infer_education(text: str) -> str:
    t = text.lower()
    for level, kws in EDU_KEYWORDS.items():
        if any(kw in t for kw in kws):
            return level
    return "Graduate"


def infer_category(text: str) -> str:
    t = text.lower()
    for cat, kws in CATEGORY_KEYWORDS.items():
        if any(kw in t for kw in kws):
            return cat
    return "General"


def infer_job_type(text: str) -> str:
    t = text.lower()
    if "deputation" in t:
        return "Deputation"
    if "contract" in t or "contractual" in t:
        return "Contract"
    if "temporary" in t or "temp " in t:
        return "Temporary"
    if "walk" in t:
        return "Walk-in"
    return "Regular"


def parse_vacancies(text: str) -> int:
    m = re.search(r"(\d+)\s*(?:post|vacancy|vacancies|position|seat)", text, re.IGNORECASE)
    if m:
        return int(m.group(1))
    m = re.search(r"\b(\d+)\b", text)
    if m:
        v = int(m.group(1))
        return v if 1 <= v <= 500 else 1
    return 1


def clean_department(raw: str) -> str:
    """Tidy a raw department string from a portal (e.g.
    'DEPARTMENT OF ENVIRONMENT AND CLIMATE CHANGE' -> 'Environment & Climate Change')."""
    if not raw:
        return ""
    s = re.sub(r"(?i)^\s*(department|directorate|office|dept\.?)\s+of\s+", "", raw).strip()
    s = s.replace(" AND ", " & ").replace(" and ", " & ")
    # Title-case while keeping short connectors lowercase.
    words = s.split()
    small = {"of", "the", "for", "in", "&"}
    out = [w if w == "&" else (w.lower() if w.lower() in small else w.capitalize())
           for w in words]
    result = " ".join(out).strip()
    return result[:300] or raw[:300]


def parse_deadline(text: str) -> Optional[date]:
    if not text:
        return None
    from dateutil import parser as dateparser

    patterns = [
        r"\d{1,2}[/-]\d{1,2}[/-]\d{2,4}",
        r"\d{1,2}\s+\w+\s+\d{4}",
        r"\w+\s+\d{1,2},?\s+\d{4}",
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            try:
                return dateparser.parse(m.group(), dayfirst=True).date()
            except Exception:
                continue
    return None
