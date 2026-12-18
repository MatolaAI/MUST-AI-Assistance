
import json
import re
import faiss

from pathlib import Path
from functools import lru_cache

from src.embeddings.embedding_model import get_embedding_model


BASE_DIR = Path(__file__).resolve().parents[2]
VECTOR_DIR = BASE_DIR / "vector_store"

INDEX_PATH = VECTOR_DIR / "index.faiss"
CHUNKS_PATH = VECTOR_DIR / "chunks.json"

MIN_RELEVANCE_SCORE = 0.30
MAX_CHUNKS_PER_PAGE = 2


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
        raise ValueError(
            "FAISS index and chunks.json are inconsistent."
        )

    print(f"Vector database loaded: {index.ntotal} vectors.")

    return index, chunks


def is_definition_question(query: str):
    """
    Detect questions asking for the meaning or full form of an acronym.
    """
    patterns = [
        r"\bstand\s+for\b",
        r"\blong\s+form\b",
        r"\bfull\s+form\b",
        r"\bmeaning\s+of\b",
        r"\babbreviation\b",
        r"\bacronym\b"
    ]

    return any(
        re.search(pattern, query, re.IGNORECASE)
        for pattern in patterns
    )


def find_acronym(query: str):
    """
    Find uppercase acronyms such as MUST, MUSTSO, or ICT.
    """
    acronyms = re.findall(r"\b[A-Z][A-Z0-9]{1,9}\b", query)

    return acronyms[-1] if acronyms else None


def contains_definition(text: str, acronym: str):
    """
    Check whether a document explicitly defines an acronym.
    """

    escaped = re.escape(acronym)

    patterns = [
        rf"\b{escaped}\b\s+(?:stands for|means|refers to)\b",
        rf"\b{escaped}\b\s*:\s*[A-Z]",
        rf"\([ ]*{escaped}[ ]*\)"
    ]

    # Check whether the acronym is explicitly associated
    # with a definition or expanded university name.
    for pattern in patterns[:2]:
        if re.search(pattern, text, re.IGNORECASE):
            return True

    # Example: Mbeya University of Science and Technology (MUST)
    if re.search(patterns[2], text):
        preceding_text = text[:re.search(patterns[2], text).start()]
        if len(preceding_text.strip()) >= 10:
            return True

    return False


def retrieve_documents(query: str, top_k: int = 4):
    index, chunks = load_vector_store()

    if not query.strip():
        return []

    # Special handling for acronym-definition questions.
    # Do not return unrelated documents just because their
    # semantic similarity score is high.
    if is_definition_question(query):
        acronym = find_acronym(query)

        if acronym:
            definition_results = []

            for chunk in chunks:
                if contains_definition(chunk["text"], acronym):
                    result = chunk.copy()
                    result["score"] = 1.0
                    definition_results.append(result)

            if not definition_results:
                print(
                    f"No explicit definition found for {acronym}."
                )
                return []

            return definition_results[:top_k]

    # Normal semantic retrieval.
    model = get_embedding_model()

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    scores, indices = index.search(
        query_embedding,
        min(top_k * 3, index.ntotal)
    )

    results = []
    page_counts = {}

    for score, idx in zip(scores[0], indices[0]):
        if idx == -1:
            continue

        score = float(score)

        if score < MIN_RELEVANCE_SCORE:
            continue

        chunk = chunks[idx]

        page_key = (
            chunk["source"],
            chunk["page"]
        )

        if page_counts.get(page_key, 0) >= MAX_CHUNKS_PER_PAGE:
            continue

        result = chunk.copy()
        result["score"] = score

        results.append(result)

        page_counts[page_key] = (
            page_counts.get(page_key, 0) + 1
        )

        if len(results) >= top_k:
            break

    print(f"Retrieved {len(results)} relevant chunks.")

    return results
