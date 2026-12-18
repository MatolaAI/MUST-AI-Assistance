
from typing import List


def create_chunks(
    documents: List[dict],
    chunk_size: int = 450,
    overlap: int = 60
):
    chunks = []

    if overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    for document in documents:
        words = document["text"].split()

        start = 0

        while start < len(words):
            end = start + chunk_size

            chunk_text = " ".join(words[start:end])

            if chunk_text.strip():
                chunks.append({
                    "text": chunk_text,
                    "source": document["source"],
                    "page": document["page"]
                })

            if end >= len(words):
                break

            start = end - overlap

    print(f"Created {len(chunks)} chunks.")

    return chunks
