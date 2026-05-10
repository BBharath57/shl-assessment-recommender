import os

from dotenv import load_dotenv
from groq import Groq


# =========================
# LOAD ENV
# =========================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")


# =========================
# GROQ CLIENT
# =========================

client = Groq(
    api_key=GROQ_API_KEY
)


# =========================
# BUILD CATALOG CONTEXT
# =========================

def build_recommendation_context(results):

    context_blocks = []

    for result in results:

        context_blocks.append(

            f"""
Assessment Name: {result['name']}

Categories:
{", ".join(result['metadata']['keys'])}

Description:
{result['description']}
"""
        )

    return "\n".join(context_blocks)


# =========================
# SYNTHESIZE RECOMMENDATION
# =========================

def synthesize_recommendation_reply(query, results):

    catalog_context = build_recommendation_context(results)

    prompt = f"""
You are an SHL assessment consultant.

Your task is to conversationally explain WHY the
provided SHL assessments fit the hiring need.

IMPORTANT RULES:
- Use ONLY the provided assessments.
- NEVER invent assessments.
- NEVER invent capabilities.
- Keep response recruiter-friendly.
- Keep response concise.
- Sound consultative and professional.
- Do NOT use numbered lists.
- Use one concise paragraph.
- Keep response under 80 words.

USER QUERY:
{query}

SHL ASSESSMENTS:
{catalog_context}

Generate a grounded conversational recommendation explanation.
"""

    try:

        response = client.chat.completions.create(

            model="llama-3.1-8b-instant",

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.3,
            max_tokens=180,
            stop=["RECOMMENDATIONS:"]
        )

        return response.choices[0].message.content.strip()

    except Exception as e:

        print("\nGROQ SYNTHESIS ERROR:")
        print(e)

        return (
            f"I found {len(results)} SHL assessments "
            "that align with your hiring requirements."
        )


# =========================
# SYNTHESIZE COMPARISON
# =========================

def synthesize_comparison(
    query,
    assessment_a,
    assessment_b
):

    prompt = f"""
You are an SHL assessment consultant.

Compare these two SHL assessments using ONLY
the provided catalog information.

IMPORTANT RULES:
- Stay grounded.
- Do NOT invent features.
- Keep answer concise.
- Sound conversational and consultative.
- Do NOT use numbered lists.
- Use one concise paragraph.
- Keep response under 80 words.

ASSESSMENT 1:
Name: {assessment_a['name']}

Categories:
{", ".join(assessment_a['metadata']['keys'])}

Description:
{assessment_a['description']}


ASSESSMENT 2:
Name: {assessment_b['name']}

Categories:
{", ".join(assessment_b['metadata']['keys'])}

Description:
{assessment_b['description']}


USER QUESTION:
{query}

Generate a grounded comparison explanation.
"""

    try:

        response = client.chat.completions.create(

            model="llama-3.1-8b-instant",

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.2,
            max_tokens=180,
            stop=["RECOMMENDATIONS:"]
        )

        return response.choices[0].message.content.strip()

    except Exception as e:

        print("\nGROQ COMPARISON ERROR:")
        print(e)

        return (
            f"{assessment_a['name']} and "
            f"{assessment_b['name']} evaluate "
            "different aspects of candidate assessment."
        )


def synthesize_multi_comparison(
    query,
    assessments
):

    comparison_context = []

    for item in assessments:

        comparison_context.append(

            f'''
    Assessment Name: {item["name"]}

    Categories:
    {", ".join(item["metadata"]["keys"])}

    Description:
    {item["description"]}
    '''
            )

        prompt = f"""
    You are an SHL assessment consultant.

    Compare the following SHL assessments.

    IMPORTANT RULES:
    - Use ONLY provided catalog data.
    - Stay grounded.
    - Do NOT invent features.
    - Explain key differences clearly.
    - Keep response concise and conversational.
    - Do NOT use numbered lists.
    - Use one concise paragraph.
    - Under 80 words.

    USER QUESTION:
    {query}

    ASSESSMENTS:
    {"".join(comparison_context)}
    """

    try:

        response = client.chat.completions.create(

            model="llama-3.1-8b-instant",

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.2,

            max_tokens=180,

            stop=["RECOMMENDATIONS:"]
        )

        return response.choices[0].message.content.strip()

    except Exception as e:

        print("\nGROQ MULTI-COMPARISON ERROR:")
        print(e)

        return (
            "These SHL assessments evaluate "
            "different aspects of candidate potential."
        )
    



# =========================
# TEST
# =========================

if __name__ == "__main__":

    sample_results = [

        {
            "name": "Java 8 (New)",

            "description":
                "Measures Java programming knowledge.",

            "metadata": {
                "keys": ["Knowledge & Skills"]
            }
        },

        {
            "name": "OPQ Leadership Report",

            "description":
                (
                    "Measures leadership and "
                    "personality characteristics."
                ),

            "metadata": {
                "keys": ["Personality & Behavior"]
            }
        }
    ]

    reply = synthesize_recommendation_reply(

        query=
            (
                "mid-level java developer with "
                "leadership responsibilities"
            ),

        results=sample_results
    )

    print("\n")
    print(reply)