import json
from pathlib import Path
import faiss
from document_loader import load_pdfs
from text_chunker import chunk_pages
from embeddings import embed

def build_index(size=500, overlap=100):
    chunks = chunk_pages(load_pdfs(), size, overlap)
    vectors = embed([c["text"] for c in chunks])
    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    folder = Path(f"vector_db/index_{size}")
    folder.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(folder / "index.faiss"))
    (folder / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    print(f"Saved {index.ntotal} chunks to {folder}")

def load_index(size=500):
    folder = Path(f"vector_db/index_{size}")
    index = faiss.read_index(str(folder / "index.faiss"))
    chunks = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
    return index, chunks

if __name__ == "__main__":
    build_index(500, 100)
    build_index(1000, 150)