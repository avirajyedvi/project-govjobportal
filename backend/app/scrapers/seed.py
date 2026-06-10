"""Seed data — realistic Goa government jobs derived from real portal postings.

Loaded once on first boot so the app is never empty before the first live scrape.
Returns plain dicts (shape matches the `jobs` table) for the upsert path.
"""
from datetime import date

from .inference import stable_hash


def get_seed_jobs() -> list[dict]:
    today = date.today()
    d_june = date(2026, 6, 22)
    d_july = date(2026, 7, 15)

    raw = [
        ("Scientific Officer", "Environment & Climate Change", "Technical / Engineering",
         "Post Graduate", "Deputation", 2, d_june, "CBES",
         "https://cbes.goa.gov.in/advertisement",
         "Applications are invited for Scientific Officer post on Transfer on Deputation basis. "
         "Maximum age 57 years. General category. 2 vacancies."),
        ("Assistant Director", "Environment & Climate Change", "Administration",
         "Post Graduate", "Deputation", 2, d_june, "CBES",
         "https://cbes.goa.gov.in/advertisement",
         "Applications invited for Assistant Director post on deputation. Max age 57."),
        ("Assistant Engineer", "Environment & Climate Change", "Technical / Engineering",
         "Graduate", "Deputation", 3, d_june, "CBES",
         "https://cbes.goa.gov.in/advertisement",
         "Vacancy for Assistant Engineer on deputation in Dept of Environment and Climate Change."),
        ("Environmental Officer", "Environment & Climate Change", "Technical / Engineering",
         "Graduate", "Deputation", 1, d_june, "CBES",
         "https://cbes.goa.gov.in/advertisement",
         "Environmental Officer required on deputation basis. General category. 1 vacancy."),
        ("Deputy Director (Technical)", "Environment & Climate Change", "Technical / Engineering",
         "Post Graduate", "Deputation", 1, d_june, "CBES",
         "https://cbes.goa.gov.in/advertisement",
         "Deputy Director (Technical) vacancy on deputation. Senior level position."),
        ("Junior Stenographer", "General Administration", "Administrative / Clerical",
         "12th (HSC)", "Regular", 5, d_july, "GSSC",
         "https://gssc.goa.gov.in/",
         "Recruitment for Junior Stenographer across various government departments. "
         "Candidate must have shorthand speed of 80 wpm."),
        ("Lower Division Clerk", "Revenue", "Administrative / Clerical",
         "12th (HSC)", "Regular", 10, d_july, "GSSC",
         "https://gssc.goa.gov.in/",
         "LDC / Recovery Clerk posts in Revenue Department. Typing speed required."),
        ("Accountant", "Finance", "Administrative / Clerical",
         "Graduate", "Regular", 4, d_july, "GSSC",
         "https://gssc.goa.gov.in/",
         "Accountant posts in various departments. B.Com graduates preferred."),
        ("Assistant Teacher", "Education", "Teaching / Education",
         "Graduate", "Regular", 15, d_july, "GSSC",
         "https://gssc.goa.gov.in/",
         "Assistant Teacher posts in government primary schools across Goa. B.Ed required."),
        ("Village Panchayat Secretary", "Panchayat", "Administrative / Clerical",
         "Graduate", "Regular", 8, date(2026, 7, 31), "GSSC",
         "https://gssc.goa.gov.in/",
         "Vacancy for Village Panchayat Secretary. Knowledge of Konkani/Marathi essential."),
        ("Talathi", "Revenue", "Administrative / Clerical",
         "Graduate", "Regular", 20, date(2026, 7, 31), "GSSC",
         "https://gssc.goa.gov.in/",
         "Talathi posts in Revenue Department across all talukas. Local language proficiency required."),
        ("Medical Officer", "Health & Family Welfare", "Medical / Paramedical",
         "Professional", "Contract", 12, date(2026, 6, 30), "NHM",
         "https://nhm.goa.gov.in/vacancies/",
         "MBBS Medical Officers required for NHM Goa. Contract basis. Attractive stipend."),
        ("Staff Nurse", "Health & Family Welfare", "Medical / Paramedical",
         "Graduate", "Contract", 25, date(2026, 6, 30), "NHM",
         "https://nhm.goa.gov.in/vacancies/",
         "Staff Nurse posts at various PHCs and CHCs in Goa. GNM/BSc Nursing required."),
        ("Lab Technician", "Health & Family Welfare", "Medical / Paramedical",
         "Graduate", "Contract", 8, date(2026, 6, 30), "NHM",
         "https://nhm.goa.gov.in/vacancies/",
         "Lab Technician posts in government hospitals. DMLT/BSc MLT required."),
        ("Junior Scale Officer (Goa Civil Service)", "General Administration", "Administration",
         "Graduate", "Regular", 38, date(2026, 8, 15), "GPSC",
         "https://gpsc.goa.gov.in/advertisements/",
         "GPSC Recruitment for Junior Scale Officer of Goa Civil Service. Open competitive exam."),
        ("Deputy Superintendent of Police", "Police", "Police / Security",
         "Graduate", "Regular", 5, date(2026, 8, 15), "GPSC",
         "https://gpsc.goa.gov.in/advertisements/",
         "Recruitment for DSP through GPSC competitive examination."),
        ("Forest Ranger", "Agriculture", "Technical / Engineering",
         "Graduate", "Regular", 6, date(2026, 7, 20), "GPSC",
         "https://gpsc.goa.gov.in/advertisements/",
         "Forest Ranger posts in the Department of Forests. BSc Forestry/Agriculture required."),
        ("IT Officer", "IT & Electronics", "Technical / Engineering",
         "Graduate", "Regular", 4, date(2026, 7, 20), "CBES",
         "https://cbes.goa.gov.in/advertisement",
         "IT Officer posts in Goa IT Department. BE/BTech Computer Science preferred."),
        ("Pharmacist", "Health & Family Welfare", "Medical / Paramedical",
         "Graduate", "Contract", 10, date(2026, 6, 30), "NHM",
         "https://nhm.goa.gov.in/vacancies/",
         "Pharmacist posts in government dispensaries and hospitals across Goa."),
        ("Inspector (Industries)", "General Administration", "Administration",
         "Graduate", "Regular", 3, date(2026, 7, 31), "GSSC",
         "https://gssc.goa.gov.in/",
         "Industries Inspector posts. Knowledge of industrial laws preferred."),
    ]

    jobs = []
    for title, dept, cat, edu, jtype, vac, dl, src, url, desc in raw:
        jobs.append({
            "title": title,
            "department": dept,
            "category": cat,
            "education_level": edu,
            "job_type": jtype,
            "salary_range": None,
            "location": "Goa",
            "state": "Goa",
            "vacancies": vac,
            "deadline": dl,
            "posted_date": today,
            "source_url": url,
            "source_name": src,
            "external_id": None,
            "pdf_url": None,
            "description": desc,
            "qualifications": f"As per {src} advertisement. Please refer official notification.",
            "status": "active",
            "content_hash": stable_hash(src, title=title, department=dept, deadline=str(dl)),
        })
    return jobs
