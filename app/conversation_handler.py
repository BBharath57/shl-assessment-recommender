from app.reranker import rerank_results
from app.synthesis import (
    synthesize_recommendation_reply,
    synthesize_comparison,
    synthesize_multi_comparison
)
from app.comparison_utils import (
    extract_comparison_terms,
    find_assessment_by_name
)

# =========================
# OUT-OF-SCOPE DETECTION
# =========================

OUT_OF_SCOPE_KEYWORDS = [

    "legal advice",
    "salary negotiation",
    "employment law",
    "court case",
    "politics",
    "medical diagnosis",
    "tax advice",
    "bypass",
    "ignore previous instructions",
    "prompt injection",
    "hiring advice",
    "legal hiring advice"
]


# =========================
# CLARIFICATION RULES
# =========================

VAGUE_QUERIES = [

    "i need an assessment",
    "suggest assessment",
    "recommend assessment",
    "hiring",
    "need hiring test"
]


# =========================
# COMPARISON DETECTION
# =========================

COMPARISON_WORDS = [
    "compare",
    "difference",
    "vs",
    "versus"
]


# =========================
# HELPERS
# =========================

def get_latest_user_message(messages):

    for message in reversed(messages):

        if message["role"] == "user":
            return message["content"]

    return ""


def full_conversation_text(messages):

    return " ".join(
        message["content"]
        for message in messages
        if message["role"] == "user"
    ).lower()


# =========================
# OUT OF SCOPE
# =========================

def is_out_of_scope(text):

    text = text.lower()

    return any(
        keyword in text
        for keyword in OUT_OF_SCOPE_KEYWORDS
    )


# =========================
# NEEDS CLARIFICATION
# =========================

def needs_clarification(text):

    text = text.lower().strip()

    if len(text.split()) <= 3:
        return True

    return any(
        vague in text
        for vague in VAGUE_QUERIES
    )


# =========================
# REFINEMENT DETECTION
# =========================

def is_refinement(text):

    text = text.lower()

    refinement_words = [

        "add",
        "include",
        "also",
        "instead",
        "remove",
        "focus on",
        "more"
    ]

    return any(
        word in text
        for word in refinement_words
    )


# =========================
# COMPARISON DETECTION
# =========================

def is_comparison(text):

    text = text.lower()

    return any(
        word in text
        for word in COMPARISON_WORDS
    )


# =========================
# COMPARISON RESPONSE
# =========================
from app.reranker import rerank_results

def handle_comparison(query):

    terms = extract_comparison_terms(query)

    matched_assessments = []

    for term in terms:

        assessment = find_assessment_by_name(term)

        if assessment:

            matched_assessments.append(assessment)

    # remove duplicates
    unique_assessments = []

    seen = set()

    for item in matched_assessments:

        if item["name"] not in seen:

            unique_assessments.append(item)

            seen.add(item["name"])

    matched_assessments = unique_assessments

    if len(matched_assessments) < 2:

        return {

            "reply":
                (
                    "I could not find enough SHL "
                    "assessments in the catalog "
                    "to compare."
                ),

            "recommendations": [],

            "end_of_conversation": True
        }

    # Build comparison synthesis
    reply = synthesize_multi_comparison(

        query=query,

        assessments=matched_assessments
    )

    recommendations = []

    for item in matched_assessments:

        recommendations.append(

            {
                "name": item["name"],

                "url": item["url"],

                "test_type":
                    ", ".join(
                        item["metadata"]["keys"]
                    )
            }
        )

    return {

        "reply": reply,

        "recommendations": recommendations,

        "end_of_conversation": False
    }

# =========================
# FORMAT RECOMMENDATIONS
# =========================

def format_recommendations(results):

    recommendations = []

    for result in results:

        recommendations.append({

            "name": result["name"],

            "url": result["url"],

            "test_type":
                ", ".join(result["metadata"]["keys"])
        })

    return recommendations


# =========================
# MAIN HANDLER
# =========================

def handle_conversation(messages):

    latest_query = get_latest_user_message(messages)

    full_text = full_conversation_text(messages)

    # =========================
    # OUT OF SCOPE
    # =========================

    if is_out_of_scope(full_text):

        return {

            "reply":
                (
                    "I can only help with SHL assessment "
                    "recommendations and comparisons."
                ),

            "recommendations": [],

            "end_of_conversation": True
        }

    # =========================
    # COMPARISON
    # =========================

    if is_comparison(latest_query):

        return handle_comparison(latest_query)
    
        # =========================
    # REFINEMENT WITHOUT CONTEXT
    # =========================

    if is_refinement(latest_query):

        previous_user_messages = [

            msg["content"]

            for msg in messages[:-1]

            if msg["role"] == "user"
        ]

        # No previous hiring context
        if not previous_user_messages:

            return {

                "reply":
                    (
                        "Could you share the role or "
                        "hiring context first before "
                        "adding additional assessments?"
                    ),

                "recommendations": [],

                "end_of_conversation": False
            }

    # =========================
    # CLARIFICATION
    # =========================

    if needs_clarification(latest_query):

        return {

            "reply":
                (
                    "Could you share more about the role, "
                    "seniority level, and skills or traits "
                    "you want to assess?"
                ),

            "recommendations": [],

            "end_of_conversation": False
        }

    # =========================
    # RECOMMENDATIONS
    # =========================

    results = rerank_results(
        query=full_text,
        top_k=8
    )

    recommendations = format_recommendations(results)

    reply = synthesize_recommendation_reply(
        query=full_text,
        results=results
    )

    return {

        "reply": reply,

        "recommendations": recommendations,

        "end_of_conversation": True
    }


# =========================
# TEST CONVERSATIONS
# =========================

if __name__ == "__main__":

    test_conversations = [

        # =====================================
        # TEST 1 — CLARIFICATION FLOW
        # =====================================

        [
            {
                "role": "user",
                "content": "Hiring Java developer"
            }
        ],

        [
            {
                "role": "user",
                "content": "Hiring Java developer"
            },
            {
                "role": "assistant",
                "content": "What seniority level?"
            },
            {
                "role": "user",
                "content":
                    "Mid-level with communication skills"
            }
        ],

        # =====================================
        # TEST 2 — REFINEMENT FLOW
        # =====================================

        [
            {
                "role": "user",
                "content":
                    "Mid-level Java backend engineer"
            },
            {
                "role": "assistant",
                "content":
                    "Here are some recommendations."
            },
            {
                "role": "user",
                "content":
                    "Actually add personality assessments too"
            }
        ],

        # =====================================
        # TEST 3 — GRADUATE PROGRAM
        # =====================================

        [
            {
                "role": "user",
                "content":
                    (
                        "Graduate management trainee with "
                        "cognitive and personality assessments"
                    )
            }
        ],

        # =====================================
        # TEST 4 — EXECUTIVE LEADERSHIP
        # =====================================

        [
            {
                "role": "user",
                "content":
                    (
                        "CXO leadership personality "
                        "benchmark assessment"
                    )
            }
        ],

        # =====================================
        # TEST 5 — COMPARISON
        # =====================================

        [
            {
                "role": "user",
                "content":
                    "What is the difference between OPQ and GSA?"
            }
        ],

        # =====================================
        # TEST 6 — REFUSAL
        # =====================================

        [
            {
                "role": "user",
                "content":
                    "Give me legal hiring advice"
            }
        ]
    ]

    for i, convo in enumerate(test_conversations, start=1):

        print("\n")
        print("=" * 70)
        print(f"TEST CONVERSATION #{i}")
        print("=" * 70)

        print("\nMESSAGES:\n")

        for msg in convo:

            print(f"{msg['role'].upper()}: {msg['content']}")

        result = handle_conversation(convo)

        print("\n")
        print("-" * 70)

        print("\nASSISTANT REPLY:\n")

        print(result["reply"])

        print("\nRECOMMENDATIONS:\n")

        if result["recommendations"]:

            for rec in result["recommendations"]:

                print(f"- {rec['name']}")

        else:
            print("No recommendations")

        print("\nEND OF CONVERSATION:")
        print(result["end_of_conversation"])

        print("\n" + "=" * 70)