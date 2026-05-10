from app.retriever import semantic_search
from app.bm25_retriever import bm25_search


# =========================
# SCORE NORMALIZATION
# =========================

def normalize_scores(results, score_key="score"):
    """
    Min-max normalize scores between 0 and 1.
    """

    scores = [r[score_key] for r in results]

    min_score = min(scores)
    max_score = max(scores)

    # Avoid divide-by-zero
    if max_score == min_score:
        for r in results:
            r["normalized_score"] = 1.0
        return results

    for r in results:
        r["normalized_score"] = (
            (r[score_key] - min_score)
            / (max_score - min_score)
        )

    return results


# =========================
# HYBRID SEARCH
# =========================

def hybrid_search(
    query,
    semantic_top_k=20,
    bm25_top_k=20,
    final_top_k=10,
    semantic_weight=0.6,
    bm25_weight=0.4
):
    """
    Hybrid retrieval using:
    - semantic FAISS retrieval
    - BM25 keyword retrieval
    """

    # =========================
    # GET RETRIEVAL RESULTS
    # =========================

    semantic_results = semantic_search(
        query,
        top_k=semantic_top_k
    )

    bm25_results = bm25_search(
        query,
        top_k=bm25_top_k
    )

    # =========================
    # NORMALIZE SCORES
    # =========================

    semantic_results = normalize_scores(semantic_results)
    bm25_results = normalize_scores(bm25_results)

    # =========================
    # MERGE RESULTS
    # =========================

    merged = {}

    # Add semantic results
    for result in semantic_results:

        url = result["url"]

        merged[url] = {
            **result,
            "semantic_score": result["normalized_score"],
            "bm25_score": 0.0
        }

    # Add BM25 results
    for result in bm25_results:

        url = result["url"]

        if url not in merged:

            merged[url] = {
                **result,
                "semantic_score": 0.0,
                "bm25_score": result["normalized_score"]
            }

        else:
            merged[url]["bm25_score"] = result["normalized_score"]

    # =========================
    # COMPUTE HYBRID SCORE
    # =========================

    final_results = []

    for _, result in merged.items():

        hybrid_score = (
            semantic_weight * result["semantic_score"]
            +
            bm25_weight * result["bm25_score"]
        )

        result["hybrid_score"] = hybrid_score

        final_results.append(result)

    # =========================
    # SORT FINAL RESULTS
    # =========================

    final_results.sort(
        key=lambda x: x["hybrid_score"],
        reverse=True
    )

    return final_results[:final_top_k]


# =========================
# TEST HYBRID SEARCH
# =========================

if __name__ == "__main__":

    query = "mid-level java developer with communication skills"

    results = hybrid_search(query)

    print("\n===================================")
    print(f"QUERY:\n{query}")
    print("===================================\n")

    for i, result in enumerate(results, start=1):

        print(f"Rank #{i}")

        print(f"Hybrid Score: {result['hybrid_score']:.4f}")

        print(f"Semantic Score: {result['semantic_score']:.4f}")

        print(f"BM25 Score: {result['bm25_score']:.4f}")

        print(f"Name: {result['name']}")

        print(f"URL: {result['url']}")

        print(f"Categories: {result['metadata']['keys']}")

        print("-" * 60)