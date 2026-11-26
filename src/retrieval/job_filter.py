import os
import sys
from datetime import datetime, timedelta
from concurrent.futures import ThreadPoolExecutor

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import requests
from config import MAX_JOB_AGE_DAYS, ALLOW_UNVERIFIED_LINKS

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
}

_link_cache = {}


def valid_url(url):
    return isinstance(url, str) and url.startswith(("http://", "https://"))


def parse_date(value):
    try:
        return datetime.strptime(str(value)[:10], "%Y-%m-%d")
    except ValueError:
        return None


def is_fresh(date_str):
    posted = parse_date(date_str)
    if posted is None:
        return False  # date nahi pata to dikhana nahi
    return posted >= datetime.now() - timedelta(days=MAX_JOB_AGE_DAYS)


def check_link(url):
    """Return: 'live' | 'dead' | 'unknown'"""
    if url in _link_cache:
        return _link_cache[url]

    status = "unknown"
    try:
        r = requests.get(url, headers=HEADERS, timeout=8, allow_redirects=True, stream=True)
        code = r.status_code
        r.close()
        if code < 400:
            status = "live"
        elif code in (404, 410):
            status = "dead"
    except requests.RequestException:
        status = "unknown"

    _link_cache[url] = status
    return status


def clean_chunks(chunks, limit=None):
    """Jobs: link + taaza + link dead na ho. Baaki chunks (interviews) jaisay hain waisay."""
    others, candidates, seen_links = [], [], set()

    for c in chunks:
        meta = c["metadata"]
        if meta.get("category") != "job":
            others.append(c)
            continue
        link = meta.get("link", "")
        if not valid_url(link) or link in seen_links:
            continue
        if not is_fresh(meta.get("date_posted", "")):
            continue
        seen_links.add(link)
        candidates.append(c)

    with ThreadPoolExecutor(max_workers=8) as pool:
        statuses = list(pool.map(check_link, [c["metadata"]["link"] for c in candidates]))

    kept = []
    for c, status in zip(candidates, statuses):
        if status == "dead":
            continue
        if status == "unknown" and not ALLOW_UNVERIFIED_LINKS:
            continue
        c["link_status"] = status
        kept.append(c)

    result = sorted(others + kept, key=lambda c: c["distance"])
    return result[:limit] if limit else result