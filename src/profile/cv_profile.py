import os
import sys
import re
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import fitz  # pymupdf
from config import LLM_MODEL, get_groq_client

FIELDS = [
    "Web Development", "Mobile Development", "AI/ML", "Data Science",
    "Software Engineering", "DevOps/Cloud", "Cybersecurity", "Networking",
    "QA/Testing", "UI/UX", "Database/Backend", "General CS",
]


def extract_text(pdf_file):
    data = pdf_file.read() if hasattr(pdf_file, "read") else open(pdf_file, "rb").read()
    doc = fitz.open(stream=data, filetype="pdf")
    return "\n".join(page.get_text() for page in doc)


def _extract_json(raw):
    match = re.search(r"\{.*\}", raw, re.DOTALL)
    if not match:
        raise ValueError("AI ne valid JSON nahi diya")
    return json.loads(match.group(0))


def parse_profile(pdf_file):
    client = get_groq_client()
    text = extract_text(pdf_file)
    if not text.strip():
        raise ValueError("PDF se text nahi aaya. Shayad scanned/image PDF hai.")

    prompt = f"""Extract a profile from this CV. Return ONLY a JSON object, no markdown, no extra text:
{{
  "name": "full name or N/A",
  "current_role": "current or most recent job title, or 'Student' / 'Fresher' if none",
  "experience_years": 0,
  "level": "one of: intern, junior, mid, senior",
  "field": "one of: {', '.join(FIELDS)}",
  "skills": ["up to 12 main technical skills"],
  "summary": "one sentence about the person"
}}

CV Text:
{text[:6000]}"""

    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": "You are a CV parser. Output only valid JSON."},
            {"role": "user", "content": prompt},
        ],
        max_tokens=2000,
    )

    profile = _extract_json(response.choices[0].message.content or "")

    # defaults taake baad mein KeyError na aaye
    profile.setdefault("name", "N/A")
    profile.setdefault("current_role", "Fresher")
    profile.setdefault("experience_years", 0)
    profile.setdefault("level", "junior")
    profile.setdefault("field", "General CS")
    profile.setdefault("skills", [])
    profile.setdefault("summary", "")
    return profile


if __name__ == "__main__":
    path = input("CV PDF ka path: ").strip().strip('"')
    print(json.dumps(parse_profile(path), indent=2, ensure_ascii=False))