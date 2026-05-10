import re


# =========================
# SKILL EXTRACTION
# =========================

COMMON_SKILLS = [
    "java",
    "python",
    "sql",
    ".net",
    "c#",
    "aws",
    "azure",
    "docker",
    "kubernetes",
    "react",
    "node",
    "html",
    "css",
    "javascript",
    "typescript",
    "spring",
    "django",
    "flask",
    "api",
    "microservices",
    "devops",
    "cloud"
]


# =========================
# SENIORITY DETECTION
# =========================

SENIORITY_PATTERNS = {

    "graduate": [
        "graduate",
        "fresher",
        "campus",
        "entry-level",
        "junior"
    ],

    "mid-level": [
        "mid-level",
        "mid level",
        "3 years",
        "4 years",
        "5 years"
    ],

    "senior": [
        "senior",
        "lead",
        "principal",
        "architect",
        "staff engineer",
        "tech lead"
    ],

    "executive": [
        "director",
        "vp",
        "vice president",
        "executive",
        "cxo",
        "cto",
        "ceo",
        
    ]
}


# =========================
# BEHAVIORAL SIGNALS
# =========================

BEHAVIORAL_SIGNALS = [
    "communication",
    "leadership",
    "stakeholder",
    "collaboration",
    "teamwork",
    "interpersonal",
    "managerial",
    "people management",
    "behavior",
    "personality"
]


# =========================
# ASSESSMENT NEEDS
# =========================

ASSESSMENT_PATTERNS = {

    "technical": [
        "developer",
        "engineer",
        "coding",
        "technical",
        "software"
    ],

    "personality": [
        "personality",
        "behavioral",
        "behavior"
    ],

    "cognitive": [
        "cognitive",
        "aptitude",
        "reasoning",
        "problem solving"
    ],

    "situational": [
        "situational",
        "scenario",
        "sjt"
    ]
}


# =========================
# HELPERS
# =========================

def extract_skills(query):

    query_lower = query.lower()

    skills = []

    for skill in COMMON_SKILLS:

        if skill in query_lower:
            skills.append(skill)

    return list(set(skills))


def detect_seniority(query):

    query_lower = query.lower()

    for seniority, patterns in SENIORITY_PATTERNS.items():

        for pattern in patterns:

            if pattern in query_lower:
                return seniority

    return None


def extract_behavioral_requirements(query):

    query_lower = query.lower()

    found = []

    for signal in BEHAVIORAL_SIGNALS:

        if signal in query_lower:
            found.append(signal)

    return list(set(found))


def detect_assessment_needs(query):

    query_lower = query.lower()

    detected = []

    for assessment_type, patterns in ASSESSMENT_PATTERNS.items():

        for pattern in patterns:

            if pattern in query_lower:
                detected.append(assessment_type)
                break

    return list(set(detected))


def detect_role_type(query):

    query_lower = query.lower()

    if any(
        x in query_lower
        for x in ["developer", "engineer", "architect"]
    ):
        return "software_engineering"

    if any(
        x in query_lower
        for x in ["manager", "director", "vp", "cto", "ceo"]
    ):
        return "leadership"

    return None


# =========================
# MAIN ANALYZER
# =========================

def analyze_query(query):

    analysis = {

        "original_query": query,

        "seniority": detect_seniority(query),

        "skills": extract_skills(query),

        "behavioral_requirements":
            extract_behavioral_requirements(query),

        "assessment_needs":
            detect_assessment_needs(query),

        "role_type":
            detect_role_type(query)
    }

    return analysis


# =========================
# TEST
# =========================

if __name__ == "__main__":

    queries = [

        "mid-level java developer with communication skills",

        "graduate management trainee with cognitive and personality assessments",

        "senior .net architect with stakeholder management",

        "cto leadership personality evaluation",

        "backend-heavy senior full-stack engineer using Java, AWS, Docker and SQL"
    ]

    for query in queries:

        result = analyze_query(query)

        print("\n===================================")
        print(f"QUERY:\n{query}")
        print("===================================")

        for key, value in result.items():

            print(f"\n{key}:")
            print(value)

        print("\n" + "=" * 60)