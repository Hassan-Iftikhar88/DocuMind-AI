import re
from pathlib import Path
import pymupdf

def clean_text(text):
    """Remove dot leaders, extra spaces and line breaks."""
    text = re.sub(r"(\.\s*){4,}", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def load_pdfs(folder="data/raw_documents"):
    pages = []
    for pdf_path in sorted(Path(folder).glob("*.pdf")):
        with pymupdf.open(pdf_path) as doc:
            for number, page in enumerate(doc, start=1):
                text = clean_text(page.get_text())
                if not text:
                    print(f"No text: {pdf_path.name}, page {number}")
                    continue
                pages.append({"document": pdf_path.name, "page": number, "text": text})
    return pages

if __name__ == "__main__":
    pages = load_pdfs()
    print("Pages with text:", len(pages))
    if pages:
        print(pages[0]["document"], "| page", pages[0]["page"])
        print(pages[0]["text"][:300])