import json
import os
import sys
from datetime import datetime

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import chromadb
from sentence_transformers import SentenceTransformer
from config import JOBS_PATH, EMBEDDING_MODEL, VECTORDB_PATH, COLLECTION_NAME
from src.scraper.jobspy_scraper import fetch_jobs, make_job_id
from src.ingestion.loader import job_to_document, has_valid_link
from src.ingestion.chunker import chunk_documents
from src.retrieval.job_filter import is_fresh

BATCH_SIZE = 64


def load_existing():
    if not os.path.exists(JOBS_PATH):
        return []
    with open(JOBS_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def parent_id(chunk_id):
    return chunk_id.rsplit("_chunk", 1)[0]


def update():
    print(f"=== Job update: {datetime.now():%Y-%m-%d %H:%M} ===")

    new_jobs = fetch_jobs()
    if not new_jobs:
        print("Scrape se koi job nahi aayi (block ya error ho sakta hai). Purana data waisa hi chhor diya.")
        return

    # purane + naye merge (naye override karein), stable id se duplicates khatam
    merged = {}
    for job in load_existing() + new_jobs:
        job["id"] = make_job_id(job)
        merged[job["id"]] = job

    # sirf link wali aur taaza jobs rakho
    keep = [j for j in merged.values() if has_valid_link(j) and is_fresh(j.get("date_posted", ""))]
    print(f"Total jobs (merge + filter ke baad): {len(keep)}")

    os.makedirs(os.path.dirname(JOBS_PATH), exist_ok=True)
    with open(JOBS_PATH, "w", encoding="utf-8") as f:
        json.dump(keep, f, indent=2, ensure_ascii=False)

    # ChromaDB sync
    client = chromadb.PersistentClient(path=VECTORDB_PATH)
    collection = client.get_or_create_collection(COLLECTION_NAME)

    existing_chunk_ids = collection.get(where={"category": "job"}, include=[])["ids"]
    existing_parents = {parent_id(c) for c in existing_chunk_ids}
    current_parents = {f"job_{j['id']}" for j in keep}

    # 1. purani / expire jobs hatao
    stale = [c for c in existing_chunk_ids if parent_id(c) not in current_parents]
    for i in range(0, len(stale), 500):
        collection.delete(ids=stale[i:i + 500])
    print(f"Purane chunks hataye: {len(stale)}")

    # 2. sirf naye jobs embed karo
    to_add = [j for j in keep if f"job_{j['id']}" not in existing_parents]
    chunks = chunk_documents([job_to_document(j) for j in to_add])
    print(f"Naye jobs: {len(to_add)} ({len(chunks)} chunks)")

    if chunks:
        model = SentenceTransformer(EMBEDDING_MODEL)
        for start in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[start:start + BATCH_SIZE]
            texts = [c["text"] for c in batch]
            collection.upsert(
                ids=[c["id"] for c in batch],
                documents=texts,
                embeddings=model.encode(texts).tolist(),
                metadatas=[c["metadata"] for c in batch],
            )

    # app ko batao ke data badal gaya hai
    with open(os.path.join(VECTORDB_PATH, "last_update.txt"), "w") as f:
        f.write(datetime.now().isoformat())

    print(f"Done. Chroma mein ab {collection.count()} chunks hain (jobs + interviews).")


if __name__ == "__main__":
    update()