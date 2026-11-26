import hashlib
import json
import os
import re
import time
from datetime import datetime

import pandas as pd
from jobspy import scrape_jobs

JOBS_OUT = "data/raw/jobs.json"
INTERN_RE = re.compile(r"\b(intern|interns|internship|internships|trainee)\b", re.I)

SEARCH_TERMS = [
    # internships (freshers ke liye)
    "internship Pakistan",
    "software engineer intern Pakistan",
    "web development intern Pakistan",
    "flutter intern Pakistan",
    "data science intern Pakistan",
    "AI intern Pakistan",
    "trainee software engineer Pakistan",
    # regular roles
    "AI engineer Pakistan",
    "flutter developer Pakistan",
    "python developer Pakistan",
    "data scientist Pakistan",
    "machine learning engineer Pakistan",
    "web developer Pakistan",
    "react developer Pakistan",
    "backend developer Pakistan",
    "full stack developer Pakistan",
    "devops engineer Pakistan",
    "QA engineer Pakistan",
    "cyber security Pakistan",
]


def val(row, key, default=""):
    v = row.get(key, default)
    try:
        if v is None or pd.isna(v):
            return default
    except (TypeError, ValueError):
        pass
    return str(v).strip()


def clean_date(value):
    today = datetime.now().strftime("%Y-%m-%d")
    try:
        if value is None or pd.isna(value):
            return today  # hours_old filter ki wajah se job taaza hi hai
    except (TypeError, ValueError):
        pass
    text = str(value)[:10]
    try:
        datetime.strptime(text, "%Y-%m-%d")
        return text
    except ValueError:
        return today


def detect_field(title):
    t = title.lower()
    if any(x in t for x in ["flutter", "mobile", "android", "ios"]):
        return "Mobile Development"
    if any(x in t for x in ["ai ", " ai", "machine learning", "deep learning", "ml "]):
        return "AI/ML"
    if any(x in t for x in ["data scien", "data analyst", "business intelligence"]):
        return "Data Science"
    if any(x in t for x in ["devops", "cloud", "sre", "aws"]):
        return "DevOps/Cloud"
    if any(x in t for x in ["security", "cyber"]):
        return "Cybersecurity"
    if any(x in t for x in ["qa", "test", "quality"]):
        return "QA/Testing"
    if any(x in t for x in ["web", "react", "laravel", "django", "frontend", "front-end", "backend", "back-end"]):
        return "Web Development"
    if any(x in t for x in ["python", "java", "software", "full stack", "fullstack", ".net"]):
        return "Software Engineering"
    return "General CS"


def job_key(job):
    link = str(job.get("apply_link", ""))
    if link.startswith(("http://", "https://")):
        return link
    return f"{job.get('title')}|{job.get('company')}|{job.get('location')}".lower()


def make_job_id(job):
    return hashlib.md5(job_key(job).encode("utf-8")).hexdigest()[:12]


def scrape_term(term, results=20):
    print(f"\n--- {term} ---")
    try:
        df = scrape_jobs(
            site_name=["linkedin", "indeed", "glassdoor"],
            search_term=term,
            location="Pakistan",
            results_wanted=results,
            hours_old=720,
            country_indeed="Pakistan",
        )
    except Exception as e:
        print(f"  Scrape error: {e}")
        return []

    if df is None or df.empty:
        print("  Koi result nahi")
        return []

    jobs = []
    for _, row in df.iterrows():
        title = val(row, "title", "N/A")
        link = val(row, "job_url", "")
        if not link.startswith(("http://", "https://")):
            continue

        min_a, max_a, cur = val(row, "min_amount"), val(row, "max_amount"), val(row, "currency")
        salary = f"{min_a}-{max_a} {cur}".strip() if (min_a or max_a) else "N/A"
        is_intern = bool(INTERN_RE.search(title)) or "intern" in val(row, "job_type").lower()

        job = {
            "category": "job",
            "title": title,
            "company": val(row, "company", "N/A"),
            "location": val(row, "location", "N/A"),
            "description": val(row, "description", "N/A")[:1000],
            "experience_required": "N/A",
            "salary_range": salary,
            "skills_required": [],
            "job_type": "internship" if is_intern else (val(row, "job_type") or "full-time"),
            "field": detect_field(title),
            "apply_link": link,
            "source": val(row, "site", "N/A"),
            "date_posted": clean_date(row.get("date_posted")),
        }
        job["id"] = make_job_id(job)
        jobs.append(job)
        print(f"  ✓ {title} — {job['company']}")
    return jobs


def fetch_jobs(results_per_term=20):
    all_jobs = {}
    for term in SEARCH_TERMS:
        for job in scrape_term(term, results_per_term):
            all_jobs[job["id"]] = job
        time.sleep(2)
    return list(all_jobs.values())


if __name__ == "__main__":
    jobs = fetch_jobs()
    os.makedirs("data/raw", exist_ok=True)
    with open(JOBS_OUT, "w", encoding="utf-8") as f:
        json.dump(jobs, f, indent=2, ensure_ascii=False)
    print(f"\nSaved {len(jobs)} jobs: {JOBS_OUT}")