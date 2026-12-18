
import json
import faiss
import numpy as np

from pathlib import Path
from functools import lru_cache

from src.embeddings.embedding_model import (
    get_embedding_model
)


BASE_DIR = Path(__file__).resolve().parents[2]
VECTOR_DIR = BASE_DIR / "vector_store"

INDEX_PATH = VECTOR_DIR / "index.faiss"
CHUNKS_PATH = VECTOR_DIR / "chunks.json"


@lru_cache(maxsize=1)
def load_vector_store():
    if not INDEX_PATH.exists() or not CHUNKS_PATH.exists():
        raise FileNotFoundError(
            "FAISS index not found. Build the index first."
        )

    print("Loading FAISS vector database...")

    index = faiss.read_index(str(INDEX_PATH))

    with open(CHUNKS_PATH, "r", encoding="utf-8") as file:
        chunks = json.load(file)

    if index.ntotal != len(chunks):
        raise ValueError("FAISS index and chunks.json are inconsistent.")

    print("Vector database loaded.")

    return index, chunks


def retrieve_documents(query: str, top_k: int = 4):
    index, chunks = load_vector_store()

    model = get_embedding_model()

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    scores, indices = index.search(
        query_embedding,
        min(top_k, index.ntotal)
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        result = chunks[idx].copy()
        result["score"] = float(score)

        results.append(result)

    return results
