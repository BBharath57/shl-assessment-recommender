import json
import os

from rank_bm25 import BM25Okapi


# =========================
# PATHS
# =========================

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

PROCESSED_CATALOG_PATH = os.path.join(
    BASE_DIR,
    "data",
    "processed_catalog.json"
)


# =========================
# LOAD PROCESSED CATALOG
# =========================

print("Loading processed catalog...")

with open(PROCESSED_CATALOG_PATH, "r", encoding="utf-8") as f:
    catalog = json.load(f)

print(f"Loaded {len(catalog)} assessments.\n")


# =========================
# PREPARE BM25 CORPUS
# =========================

print("Preparing BM25 corpus...\n")


def tokenize(text):
    """
    Simple tokenizer for BM25.
    """

    return text.lower().split()


documents = [
    item["search_text"]
    for item in catalog
]

tokenized_corpus = [
    tokenize(doc)
    for doc in documents
]


# =========================
# BUILD BM25 INDEX
# =========================

bm25 = BM25Okapi(tokenized_corpus)

print("BM25 index created successfully!\n")


# =========================
# BM25 SEARCH FUNCTION
# =========================

def bm25_search(query, top_k=20):
    """
    Perform keyword-based BM25 retrieval.
    """

    tokenized_query = tokenize(query)

    scores = bm25.get_scores(tokenized_query)

    # Sort scores descending
    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    results = []

    for idx in ranked_indices[:top_k]:

        assessment = catalog[idx]

        results.append({
            "score": float(scores[idx]),
            "name": assessment["name"],
            "url": assessment["url"],
            "description": assessment["description"],
            "metadata": assessment["metadata"]
        })

    return results


# =========================
# TEST BM25 SEARCH
# =========================

if __name__ == "__main__":

    query = "mid-level java developer with communication skills"

    results = bm25_search(query, top_k=8)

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