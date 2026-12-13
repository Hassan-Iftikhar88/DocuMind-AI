from embeddings import embed
from vector_store import load_index

def retrieve(question, size=500, top_k=3, document=None):
    index, chunks = load_index(size)
    # If one document is chosen, rank all chunks and then filter
    count = len(chunks) if document else top_k
    scores, ids = index.search(embed([question]), count)

    results = []
    for score, i in zip(scores[0], ids[0]):
        chunk = chunks[i]
        if document and chunk["document"] != document:
            continue
        results.append({**chunk, "score": float(score)})
        if len(results) == top_k:
            break
    return results

if __name__ == "__main__":
    question = input("Ask a question: ")
    for r in retrieve(question):
        print(f"\n{r['document']} | page {r['page']} | score {r['score']:.2f}")
        print(r["text"])