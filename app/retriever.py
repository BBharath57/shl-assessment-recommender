import os
import pickle

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer


# =========================
# PATHS
# =========================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FAISS_INDEX_PATH = os.path.join(
    BASE_DIR,
    "vectorstore",
    "faiss_index.bin"
)

METADATA_PATH = os.path.join(
    BASE_DIR,
    "vectorstore",
    "metadata.pkl"
)


# =========================
# LOAD EMBEDDING MODEL
# =========================

print("Loading embedding model...")

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

print("Embedding model loaded.\n")


# =========================
# LOAD FAISS INDEX
# =========================

print("Loading FAISS index...")

index = faiss.read_index(FAISS_INDEX_PATH)

print(f"FAISS index loaded with {index.ntotal} vectors.\n")


# =========================
# LOAD METADATA
# =========================

print("Loading metadata...")

with open(METADATA_PATH, "rb") as f:
    metadata = pickle.load(f)

print(f"Loaded metadata for {len(metadata)} assessments.\n")


# =========================
# SEARCH FUNCTION
# =========================

def semantic_search(query, top_k=5):
    """
    Perform semantic similarity search.
    """

    # Generate query embedding
    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    )

    # Normalize query vector
    faiss.normalize_L2(query_embedding)

    # Search FAISS index
    scores, indices = index.search(query_embedding, top_k)

    results = []

    for score, idx in zip(scores[0], indices[0]):

        assessment = metadata[idx]

        results.append({
            "score": float(score),
            "name": assessment["name"],
            "url": assessment["url"],
            "description": assessment["description"],
            "metadata": assessment["metadata"]
        })

    return results


# =========================
# TEST SEARCH
# =========================

if __name__ == "__main__":

    query = "stakeholder communication skills"

    results = semantic_search(query, top_k=5)

    print("\n===================================")
    print(f"QUERY:\n{query}")
    print("===================================\n")

    for i, result in enumerate(results, start=1):

        print(f"Rank #{i}")
        print(f"Score: {result['score']:.4f}")
        print(f"Name: {result['name']}")
        print(f"URL: {result['url']}")
        print(f"Categories: {result['metadata']['keys']}")
        print("-" * 50)