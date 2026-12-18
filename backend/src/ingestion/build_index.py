
import json
import faiss
from pathlib import Path

from src.ingestion.pdf_loader import load_pdfs
from src.ingestion.text_cleaner import clean_text
from src.ingestion.chunker import create_chunks
from src.embeddings.embedding_model import generate_embeddings


BASE_DIR = Path(__file__).resolve().parents[2]
VECTOR_DIR = BASE_DIR / "vector_store"

INDEX_PATH = VECTOR_DIR / "index.faiss"
CHUNKS_PATH = VECTOR_DIR / "chunks.json"


def build_index():
    VECTOR_DIR.mkdir(parents=True, exist_ok=True)

    print("\n1. Loading PDF documents...")

    documents = load_pdfs()

    print("\n2. Cleaning extracted text...")

    for document in documents:
        document["text"] = clean_text(document["text"])

    documents = [
        document for document in documents
        if document["text"]
    ]

    print("\n3. Creating chunks...")

    chunks = create_chunks(
        documents,
        chunk_size=450,
        overlap=60
    )

    if not chunks:
        raise ValueError("No text chunks were generated.")

    print("\n4. Generating embeddings...")

    texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(texts)

    print("\n5. Creating FAISS index...")

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings.astype("float32"))

    print("\n6. Saving FAISS index...")

    faiss.write_index(index, str(INDEX_PATH))

    with open(CHUNKS_PATH, "w", encoding="utf-8") as file:
        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\n================================")
    print("MUST KNOWLEDGE BASE CREATED!")
    print("================================")
    print(f"PDF pages: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Vector dimensions: {dimension}")
    print(f"FAISS vectors: {index.ntotal}")


if __name__ == "__main__":
    build_index()
