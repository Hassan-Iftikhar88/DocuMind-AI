from sentence_transformers import SentenceTransformer

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

def embed(texts):
    return model.encode(texts, normalize_embeddings=True)

if __name__ == "__main__":
    sentences = [
        "What is the minimum CGPA for admission?",
        "Applicants need a certain grade point average to enrol.",
        "The cafeteria serves lunch at noon.",
    ]
    vectors = embed(sentences)
    print("Shape:", vectors.shape)
    print("Similar meaning:", round(float(vectors[0] @ vectors[1]), 2))
    print("Different meaning:", round(float(vectors[0] @ vectors[2]), 2))