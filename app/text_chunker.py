from document_loader import load_pdfs

def chunk_pages(pages, size=500, overlap=100):
    chunks = []
    for page in pages:
        text = page["text"]
        start, number = 0, 1
        while start < len(text):
            chunks.append({
                "chunk_id": f"{page['document']}_p{page['page']}_c{number}",
                "document": page["document"],
                "page": page["page"],
                "text": text[start:start + size],
            })
            if start + size >= len(text):
                break
            start += size - overlap
            number += 1
    return chunks

if __name__ == "__main__":
    pages = load_pdfs()
    for size, overlap in [(500, 100), (1000, 150)]:
        chunks = chunk_pages(pages, size, overlap)
        print(f"Size {size}, overlap {overlap}: {len(chunks)} chunks")
    print(chunks[1])