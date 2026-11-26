import os
import re
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from groq import Groq
from config import GROQ_API_KEY, LLM_MODEL, MAX_TOKENS, MAX_JOB_AGE_DAYS
from src.retrieval.retriever import retrieve
from src.retrieval.job_filter import clean_chunks

client = Groq(api_key=GROQ_API_KEY)

INTERN_RE = re.compile(r"\b(intern|interns|internship|internships|trainee)\b", re.I)

CHAT_PROMPT = """You are a career assistant for Pakistani IT students and professionals (all IT fields).
You are given CONTEXT retrieved from our own database of Pakistani job postings and interview questions.

Rules:
1. If the context answers the question, use it. For jobs mention company, location, posted date and the exact Link from the context.
2. If a job's Link status is "unverified", add a short note: "link verify nahi ho saka".
3. Never invent jobs, companies or links. Never output a link that is not in the context.
4. If the context does NOT contain the answer, you may answer from general knowledge, but start that part with:
   "Note: yeh hamare data mein nahi hai, general jawab hai."
5. Be concise and practical. Reply in the user's language (English or Roman Urdu/Hinglish)."""

JOB_MATCH_PROMPT = """You are a career advisor for the Pakistani IT job market.
You get a candidate PROFILE and JOB POSTINGS from our database. All postings have a link and are recent.
Pick the best matches (up to 5). For each give:
- Job title, company, location, posted date
- The exact Link from the posting (copy it exactly, never change it)
- Why it matches (role, skills, level)
- Skills the candidate is missing
If a posting's Link status is "unverified", add: "link verify nahi ho saka".
If the candidate is a fresher, the postings are ordered with internships first: prefer internships and put them at the top.
If no internship is available for a fresher, say so clearly and then show entry-level roles instead.
Use ONLY the postings given. Judge experience level from title and description.
If fewer than 5 fit, say so honestly.
Present the roles as clearly separated numbered sections, not as one wide Markdown table.
For each role use this structure: "1. Job title" followed by Company, Location, Posted, Link, "Why it matches", and "Skills missing".
Keep each field on its own labeled line and keep explanations concise.
Reply in Roman Urdu/Hinglish mixed with English technical terms."""

INTERVIEW_PROMPT = """You are an interview coach for the Pakistani IT industry.
You get a candidate PROFILE and INTERVIEW QUESTIONS from our database.
Write a preparation plan with 2 clearly separated sections:

Section 1: "Hamare data se sawal" - the most relevant questions for this candidate's field and level, with short model answers.
Section 2: "General knowledge (hamare data mein nahi)" - topics and typical questions for this role and field that the list does not cover, plus tips for interviews at Pakistani IT companies. Label this clearly as general advice, not from our data.

Be honest if our database does not cover the candidate's field well. Reply in Roman Urdu/Hinglish mixed with English technical terms."""

CV_GAP_PROMPT = """You are a CV and job-requirements analyst for the Pakistani IT market.
Compare the candidate profile against the retrieved CURRENT JOB POSTINGS.
Use only facts present in the profile and postings. Never invent skills or experience.

Return a structured report with these exact sections:
1. "Matched skills" - list the candidate skills that directly satisfy job requirements.
2. "CV gaps by job" - for each relevant job, give: job title, company, missing required skills, missing experience or qualification, and impact (High/Medium/Low).
3. "What to change in your CV" - give a rewritten professional summary, keyword additions based on real job requirements, and specific CV bullet improvements using the candidate's existing experience.
4. "Learning plan" - give a short priority-ordered plan for missing skills that is honest and practical.
5. "Do not add" - clearly identify items from postings that the candidate does not have and must not be claimed.

Keep the output concise, actionable, and easy to scan. Label inferred suggestions clearly."""


def is_fresher(profile):
    try:
        years = float(profile.get("experience_years") or 0)
    except (TypeError, ValueError):
        years = 0
    return profile.get("level") == "intern" or years <= 1


def is_internship(chunk):
    for line in chunk["text"].split("\n")[:5]:
        if line.startswith(("Job:", "Type:")) and INTERN_RE.search(line):
            return True
    return False


def format_chunk(i, c):
    meta = c["metadata"]
    if meta.get("category") == "job":
        return (
            f"[Source {i}]\n{c['text']}\n"
            f"Link: {meta.get('link')}\n"
            f"Posted: {meta.get('date_posted')}\n"
            f"Link status: {'verified live' if c.get('link_status') == 'live' else 'unverified'}"
        )
    return f"[Source {i}]\n{c['text']}"


def build_context(chunks):
    return "\n\n".join(format_chunk(i, c) for i, c in enumerate(chunks, 1))


def profile_to_text(profile):
    return (
        f"Name: {profile.get('name')}\n"
        f"Current role: {profile.get('current_role')}\n"
        f"Experience: {profile.get('experience_years')} years ({profile.get('level')})\n"
        f"Field: {profile.get('field')}\n"
        f"Skills: {', '.join(profile.get('skills', []))}\n"
        f"Summary: {profile.get('summary')}"
    )


def _dedupe(chunks):
    seen, unique = set(), []
    for c in chunks:
        key = c["text"][:120]
        if key not in seen:
            seen.add(key)
            unique.append(c)
    return unique


def _ask(system, user, history=None):
    messages = [{"role": "system", "content": system}]
    if history:
        messages.extend(history[-6:])
    messages.append({"role": "user", "content": user})
    response = client.chat.completions.create(
        model=LLM_MODEL,
        messages=messages,
        max_tokens=MAX_TOKENS * 2,
    )
    return response.choices[0].message.content or ""


def answer_question(question, history=None, category=None, profile=None):
    raw = retrieve(question, top_k=20, category=category)
    chunks = clean_chunks(_dedupe(raw), limit=6)

    if category == "job" and not chunks:
        return (
            f"Abhi mere data mein is sawal se match karti hui koi taaza job nahi mili "
            f"(link wali, pichle {MAX_JOB_AGE_DAYS} din ki)."
        ), []

    user = f"CONTEXT:\n{build_context(chunks)}\n\nQUESTION: {question}"
    if profile:
        user = f"CANDIDATE PROFILE:\n{profile_to_text(profile)}\n\n" + user
    return _ask(CHAT_PROMPT, user, history), chunks


def recommend_jobs(profile):
    fresher = is_fresher(profile)
    base = f"{profile['current_role']} {profile['level']} {profile['field']} " + " ".join(profile["skills"][:10])
    query = f"internship intern trainee {base}" if fresher else base

    raw = retrieve(query, top_k=40, category="job")
    chunks = clean_chunks(_dedupe(raw))

    if not chunks:
        return (
            f"Is profile ke liye koi taaza job nahi mili jiska link ho aur khulta ho "
            f"(pichle {MAX_JOB_AGE_DAYS} din). Jobs ka daily update chal raha ho to kal dobara try karo."
        ), []

    note = ""
    if fresher:
        interns = [c for c in chunks if is_internship(c)]
        others = [c for c in chunks if not is_internship(c)]
        chunks = interns + others  # internships pehle, baaki fallback
        note = f"Candidate is a FRESHER. Internship postings available: {len(interns)}. They are listed first.\n\n"
    chunks = chunks[:10]

    user = f"{note}PROFILE:\n{profile_to_text(profile)}\n\nJOB POSTINGS:\n{build_context(chunks)}"
    return _ask(JOB_MATCH_PROMPT, user), chunks


def interview_prep(profile, top_k=10):
    query = f"{profile['current_role']} {profile['field']} " + " ".join(profile["skills"][:8])
    interview_chunks = _dedupe(retrieve(query, top_k=top_k, category="interview"))
    user = f"PROFILE:\n{profile_to_text(profile)}\n\nINTERVIEW QUESTIONS:\n{build_context(interview_chunks)}"
    return _ask(INTERVIEW_PROMPT, user), interview_chunks


def cv_gap_analysis(profile, top_k=8):
    base = f"{profile['current_role']} {profile['level']} {profile['field']} " + " ".join(profile["skills"][:10])
    raw = retrieve(base, top_k=40, category="job")
    job_chunks = clean_chunks(_dedupe(raw), limit=top_k)
    if not job_chunks:
        return "Abhi current jobs ke against CV gap analysis ke liye relevant postings nahi mili.", []

    user = (
        f"PROFILE:\n{profile_to_text(profile)}\n\n"
        f"CURRENT JOB POSTINGS:\n{build_context(job_chunks)}"
    )
    return _ask(CV_GAP_PROMPT, user), job_chunks


if __name__ == "__main__":
    answer, sources = answer_question("Flutter developer ke liye kaunsi jobs hain?", category="job")
    print("Answer:\n", answer)
    print(f"\nSources used: {len(sources)}")