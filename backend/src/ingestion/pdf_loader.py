
import pymupdf
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]
PDF_DIR = BASE_DIR / "data" / "pdfs"


def load_pdfs():
    documents = []

    pdf_files = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError(
            f"No PDF documents found in {PDF_DIR}"
        )

    for pdf_path in pdf_files:
        print(f"Reading: {pdf_path.name}")

        try:
            with pymupdf.open(pdf_path) as pdf:
                for page_number, page in enumerate(pdf, start=1):
                    text = page.get_text("text")

                    if text.strip():
                        documents.append({
                            "text": text,
                            "source": pdf_path.name,
                            "page": page_number
                        })

        except Exception as error:
            print(f"Error reading {pdf_path.name}: {error}")

    print(f"Extracted {len(documents)} pages.")

    return documents
