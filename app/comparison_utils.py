import json
from pathlib import Path

# =========================
# LOAD CATALOG
# =========================
BASE_DIR = Path(__file__).resolve().parent.parent

CATALOG_PATH = BASE_DIR / "data" / "processed_catalog.json"
with open(
    CATALOG_PATH,
    "r",
    encoding="utf-8"
) as f:
    
    catalog = json.load(f)



# =========================
# NORMALIZE
# =========================

def normalize(text):

    return text.lower().strip()


def generate_acronym(text):

    words = text.split()

    acronym = ""

    for word in words:
        # skip all-uppercase abbreviations already present
        if word.isupper():

            continue

        if word[0].isalnum():

            acronym += word[0]

    return acronym.lower()


# =========================
# BUILD ALIAS INDEX
# =========================

ALIAS_INDEX = {}

for item in catalog:

    name = normalize(item["name"])

    # full normalized name
    ALIAS_INDEX[name] = item

    # acronym alias
    acronym = generate_acronym(item["name"])

    if acronym and acronym not in ALIAS_INDEX:
        ALIAS_INDEX[acronym] = item
        


# =========================
# FIND ASSESSMENT
# =========================

def find_assessment_by_name(name):

    name = normalize(name)

    # Exact alias lookup
    if name in ALIAS_INDEX:

        return ALIAS_INDEX[name]

    # Fallback substring matching
    matches = []

    for item in catalog:

        item_name = normalize(item["name"])

        if name in item_name:

            matches.append(item)

    if matches:

        matches = sorted(

            matches,

            key=lambda x: len(x["name"])
        )

        return matches[0]

    return None


# =========================
# EXTRACT COMPARISON TERMS
# =========================

def extract_comparison_terms(query):

    query = normalize(query)

    query = (
        query
        .replace(
            "what is the difference between",
            ""
        )
        .replace("compare", "")
    )

    separators = [
        " vs ",
        " versus ",
        ",",
        " and "
    ]

    temp_parts = [query]

    for sep in separators:

        new_parts = []

        for part in temp_parts:

            split_parts = part.split(sep)

            new_parts.extend(split_parts)

        temp_parts = new_parts

    cleaned = []

    for part in temp_parts:

        part = part.strip()

        if part:

            cleaned.append(part)

    return cleaned


