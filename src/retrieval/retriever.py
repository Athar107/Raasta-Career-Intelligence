import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

import chromadb
from sentence_transformers import SentenceTransformer
from config import EMBEDDING_MODEL, VECTORDB_PATH, COLLECTION_NAME, TOP_K_RESULTS

_model = None
_collection = None
_loaded_stamp = None
_MARKER = os.path.join(VECTORDB_PATH, "last_update.txt")


def _stamp():
    return os.path.getmtime(_MARKER) if os.path.exists(_MARKER) else 0


def _load():
    global _model, _collection, _loaded_stamp
    if _model is None:
        _model = SentenceTransformer(EMBEDDING_MODEL)
    stamp = _stamp()
    if _collection is None or stamp != _loaded_stamp:
        client = chromadb.PersistentClient(path=VECTORDB_PATH)
        _collection = client.get_collection(COLLECTION_NAME)
        _loaded_stamp = stamp
    return _model, _collection


def retrieve(question, top_k=TOP_K_RESULTS, category=None):
    model, collection = _load()
    query_embedding = model.encode([question]).tolist()

    where = {"category": category} if category else None
    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k,
        where=where,
    )

    chunks = []
    for text, meta, dist in zip(
        results["documents"][0],
        results["metadatas"][0],
        results["distances"][0],
    ):
        chunks.append({"text": text, "metadata": meta, "distance": dist})
    return chunks


if __name__ == "__main__":
    for i, c in enumerate(retrieve("Flutter developer internship"), 1):
        print(f"\n--- Result {i} (distance: {c['distance']:.3f}) ---")
        print(c["text"][:300])
        print("Metadata:", c["metadata"])