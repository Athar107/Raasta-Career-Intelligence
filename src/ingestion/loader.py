import json
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from config import JOBS_PATH, INTERVIEWS_PATH


def load_json(path):
    if not os.path.exists(path):
        print(f"File nahi mili: {path}")
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def has_valid_link(job):
    link = str(job.get("apply_link", ""))
    return link.startswith(("http://", "https://"))


def job_to_document(job):
    text = (
        f"Job: {job.get('title', '')}\n"
        f"Company: {job.get('company', '')}\n"
        f"Location: {job.get('location', '')}\n"
        f"Type: {job.get('job_type', '')}\n"
        f"Field: {job.get('field', '')}\n"
        f"Salary: {job.get('salary_range', '')}\n"
        f"Description: {job.get('description', '')}"
    )
    metadata = {
        "category": "job",
        "field": str(job.get("field", "")),
        "company": str(job.get("company", "")),
        "source": str(job.get("source", "")),
        "link": str(job.get("apply_link", "")),
        "date_posted": str(job.get("date_posted", ""))[:10],
    }
    return {"id": f"job_{job['id']}", "text": text, "metadata": metadata}


def interview_to_document(item):
    text = (
        f"Interview Question ({item.get('topic', 'General')}, "
        f"{item.get('difficulty', 'medium')}): {item.get('question', '')}\n"
        f"Answer: {item.get('answer', '')}"
    )
    metadata = {
        "category": "interview",
        "field": str(item.get("field", "")),
        "topic": str(item.get("topic", "")),
        "source": str(item.get("source", "")),
    }
    return {"id": f"interview_{item['id']}", "text": text, "metadata": metadata}


def load_all_documents():
    documents = []

    skipped = 0
    for job in load_json(JOBS_PATH):
        if not has_valid_link(job):
            skipped += 1
            continue
        documents.append(job_to_document(job))
    print(f"Bina link wali jobs skip ki: {skipped}")

    for item in load_json(INTERVIEWS_PATH):
        documents.append(interview_to_document(item))

    return documents


if __name__ == "__main__":
    docs = load_all_documents()
    print(f"Total documents: {len(docs)}")
    if docs:
        print("\nPehla document:")
        print(docs[0]["text"])
        print("\nMetadata:", docs[0]["metadata"])