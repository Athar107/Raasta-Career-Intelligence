import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import chromadb
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL, VECTORDB_PATH, COLLECTION_NAME
from src.ingestion.loader import load_all_documents
from src.ingestion.chunker import chunk_documents

BATCH_SIZE = 64


def build_vector_db():
    documents = load_all_documents()
    chunks = chunk_documents(documents)
    print(f"Total chunks: {len(chunks)}")

    print(f"Embedding model load ho raha hai: {EMBEDDING_MODEL}")
    model = SentenceTransformer(EMBEDDING_MODEL)

    client = chromadb.PersistentClient(path=VECTORDB_PATH)

    # purani collection hatao taake dobara chalane par duplicate na bane
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(COLLECTION_NAME)

    for start in range(0, len(chunks), BATCH_SIZE):
        batch = chunks[start:start + BATCH_SIZE]
        texts = [c["text"] for c in batch]
        embeddings = model.encode(texts).tolist()

        collection.add(
            ids=[c["id"] for c in batch],
            documents=texts,
            embeddings=embeddings,
            metadatas=[c["metadata"] for c in batch],
        )
        print(f"  Saved {min(start + BATCH_SIZE, len(chunks))}/{len(chunks)}")

    print(f"\nDone. ChromaDB mein {collection.count()} chunks stored hain: {VECTORDB_PATH}")


if __name__ == "__main__":
    build_vector_db()