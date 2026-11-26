import requests
from bs4 import BeautifulSoup
import json
import time
import uuid
from datetime import datetime
import os

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
}

def detect_field(keyword):
    keyword = keyword.lower()
    if any(x in keyword for x in ["flutter", "mobile", "android", "ios"]):
        return "Mobile Development"
    elif any(x in keyword for x in ["ai", "machine learning", "data science", "ml"]):
        return "AI/ML"
    elif any(x in keyword for x in ["web", "react", "laravel", "django"]):
        return "Web Development"
    elif any(x in keyword for x in ["python", "java", "software"]):
        return "Software Engineering"
    else:
        return "General CS"

def scrape_rozee_jobs(keyword, pages=3):
    jobs = []

    for page in range(1, pages + 1):
        url = f"https://www.rozee.pk/job/jsearch/q/{keyword.replace(' ', '+')}/fpn/{page}"
        print(f"Scraping page {page}: {url}")

        try:
            response = requests.get(url, headers=headers, timeout=10)
            soup = BeautifulSoup(response.content, "html.parser")

            # job-listing div dhundo
            listing = soup.find("div", class_="job-listing")
            if not listing:
                print("  job-listing div nahi mila")
                continue

            cards = listing.find_all("div", class_="card")
            print(f"  Cards found: {len(cards)}")

            for card in cards:
                try:
                    # title
                    title_tag = card.find("a", class_="jobtitle")
                    title = title_tag.text.strip() if title_tag else "N/A"

                    # link
                    link = "https://rozee.pk" + title_tag["href"] if title_tag and title_tag.get("href") else "N/A"

                    # company
                    company_tag = card.find("a", class_="org-name")
                    company = company_tag.text.strip() if company_tag else "N/A"

                    # location
                    location_tag = card.find("span", class_="job-location")
                    location = location_tag.text.strip() if location_tag else "N/A"

                    # description
                    desc_tag = card.find("p", class_="job-desc")
                    description = desc_tag.text.strip() if desc_tag else "N/A"

                    job = {
                        "id": str(uuid.uuid4())[:8],
                        "category": "job",
                        "title": title,
                        "company": company,
                        "location": location,
                        "description": description,
                        "experience_required": "N/A",
                        "salary_range": "N/A",
                        "skills_required": [],
                        "job_type": "internship" if "intern" in keyword.lower() else "full-time",
                        "field": detect_field(keyword),
                        "apply_link": link,
                        "source": "rozee.pk",
                        "date_posted": datetime.now().strftime("%Y-%m")
                    }

                    jobs.append(job)
                    print(f"  ✓ {title} — {company}")

                except Exception as e:
                    print(f"  Card error: {e}")
                    continue

        except Exception as e:
            print(f"Page error: {e}")
            continue

        time.sleep(2)

    return jobs

# Keywords
keywords = [
    "software engineer intern",
    "AI engineer",
    "flutter developer",
    "python developer",
    "data scientist",
    "machine learning engineer",
    "web developer",
    "react developer",
    "backend developer"
]

# Scrape all
all_jobs = []
for keyword in keywords:
    print(f"\n--- Scraping: {keyword} ---")
    jobs = scrape_rozee_jobs(keyword, pages=2)
    all_jobs.extend(jobs)
    time.sleep(3)

# Duplicates remove
seen = set()
unique_jobs = []
for job in all_jobs:
    key = f"{job['title']}_{job['company']}"
    if key not in seen:
        seen.add(key)
        unique_jobs.append(job)

# Save
os.makedirs("data/raw", exist_ok=True)

if unique_jobs:
    with open("data/raw/jobs.json", "w", encoding="utf-8") as f:
        json.dump(unique_jobs, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Total unique jobs saved: {len(unique_jobs)}")
    print("✓ Saved to data/raw/jobs.json")
else:
    print("\n✗ Koi data nahi aaya — classes aur check karni parengi")