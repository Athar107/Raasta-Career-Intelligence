import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import CHUNK_SIZE, CHUNK_OVERLAP
from src.ingestion.loader import load_all_documents

splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=["\n\n", "\n", ". ", " ", ""],
)


def chunk_documents(documents):
    chunks = []
    for doc in documents:
        pieces = splitter.split_text(doc["text"])
        for i, piece in enumerate(pieces):
            chunks.append({
                "id": f"{doc['id']}_chunk{i}",
                "text": piece,
                "metadata": {**doc["metadata"], "chunk_index": i},
            })
    return chunks


if __name__ == "__main__":
    docs = load_all_documents()
    chunks = chunk_documents(docs)
    print(f"Documents: {len(docs)}")
    print(f"Chunks   : {len(chunks)}")
    if chunks:
        print("\nPehla chunk:")
        print(chunks[0]["text"])
        print("\nMetadata:", chunks[0]["metadata"])