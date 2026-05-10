from app.hybrid_retriever import hybrid_search
from app.query_analyzer import analyze_query


# =========================
# CATEGORY BOOSTS
# =========================

CATEGORY_BOOSTS = {
    "technical": {
        "Knowledge & Skills": 0.20
    },

    "personality": {
        "Personality & Behavior": 0.25,
        "Competencies": 0.10
    },

    "cognitive": {
        "Ability & Aptitude": 0.25
    },

    "situational": {
        "Biodata & Situational Judgment": 0.25
    }
}


# =========================
# RERANK FUNCTION
# =========================

def rerank_results(query, top_k=10):

    analysis = analyze_query(query)

    results = hybrid_search(
        query=query,
        final_top_k=25
    )

    reranked = []

    for result in results:

        final_score = result["hybrid_score"]

        categories = result["metadata"]["keys"]

        # =========================
        # ASSESSMENT NEED BOOSTS
        # =========================

        for assessment_need in analysis["assessment_needs"]:

            if assessment_need in CATEGORY_BOOSTS:

                boosts = CATEGORY_BOOSTS[assessment_need]

                for category in categories:

                    if category in boosts:
                        final_score += boosts[category]

        # =========================
        # SENIORITY BOOST
        # =========================

        seniority = analysis["seniority"]

        if seniority:

            job_levels = [
                level.lower()
                for level in result["metadata"]["job_levels"]
            ]

            if seniority == "graduate":

                if any(
                    x in " ".join(job_levels)
                    for x in ["graduate", "entry-level"]
                ):
                    final_score += 0.15

            elif seniority == "executive":

                if any(
                    x in " ".join(job_levels)
                    for x in ["director", "executive", "manager"]
                ):
                    final_score += 0.15

            elif seniority == "senior":

                if any(
                    x in " ".join(job_levels)
                    for x in ["manager", "mid-professional"]
                ):
                    final_score += 0.10

        # =========================
        # DIVERSITY PENALTY
        # =========================

        name_lower = result["name"].lower()

        # Avoid too many Java-only assessments
        if (
            "communication"
            in analysis["behavioral_requirements"]
        ):

            if "java" in name_lower:
                final_score -= 0.05

        result["final_score"] = final_score

        reranked.append(result)

    # =========================
    # SORT RESULTS
    # =========================

    reranked.sort(
        key=lambda x: x["final_score"],
        reverse=True
    )

        # =========================
    # CATEGORY-AWARE DIVERSIFICATION
    # =========================

    final_results = []

    category_counts = {

        "Knowledge & Skills": 0,
        "Personality & Behavior": 0,
        "Ability & Aptitude": 0,
        "Biodata & Situational Judgment": 0,
        "Competencies": 0
    }

    # =========================
    # DYNAMIC CATEGORY LIMITS
    # =========================

    max_limits = {

        "Knowledge & Skills": 4,
        "Personality & Behavior": 3,
        "Ability & Aptitude": 2,
        "Biodata & Situational Judgment": 2,
        "Competencies": 2
    }

    # If personality requested → allow more personality
    if "personality" in analysis["assessment_needs"]:

        max_limits["Personality & Behavior"] = 4

    # If cognitive requested → allow more aptitude
    if "cognitive" in analysis["assessment_needs"]:

        max_limits["Ability & Aptitude"] = 3

    # If technical-heavy → allow more technical
    if "technical" in analysis["assessment_needs"]:

        max_limits["Knowledge & Skills"] = 5

    # =========================
    # SELECT DIVERSE RESULTS
    # =========================

    for result in reranked:

        categories = result["metadata"]["keys"]

        allowed = True

        for category in categories:

            if category in category_counts:

                if (
                    category_counts[category]
                    >= max_limits[category]
                ):

                    allowed = False
                    break

        if allowed:

            final_results.append(result)

            for category in categories:

                if category in category_counts:
                    category_counts[category] += 1

        if len(final_results) >= top_k:
            break

    return final_results


# =========================
# TEST
# =========================

if __name__ == "__main__":

    queries = [

        "mid-level java developer with communication skills",

        "graduate management trainee with cognitive and personality assessments",

        "cto leadership personality evaluation"
    ]

    for query in queries:

        results = rerank_results(query)

        print("\n===================================")
        print(f"QUERY:\n{query}")
        print("===================================\n")

        for i, result in enumerate(results, start=1):

            print(f"Rank #{i}")

            print(f"Final Score: {result['final_score']:.4f}")

            print(f"Name: {result['name']}")

            print(f"Categories: {result['metadata']['keys']}")

            print(f"Job Levels: {result['metadata']['job_levels']}")

            print("-" * 60)