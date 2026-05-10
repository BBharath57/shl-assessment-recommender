import json
import os


INPUT_PATH = "../data/shl_catalog.json"
OUTPUT_PATH = "../data/processed_catalog.json"


def build_search_text(item):
    """
    Combines useful fields into one rich searchable text.
    This improves semantic retrieval quality.
    """

    name = item.get("name", "")
    description = item.get("description", "")

    job_levels = ", ".join(item.get("job_levels", []))
    languages = ", ".join(item.get("languages", []))
    keys = ", ".join(item.get("keys", []))

    duration = item.get("duration", "")
    remote = item.get("remote", "")
    adaptive = item.get("adaptive", "")

    search_text = f"""
Assessment Name:
{name}

Description:
{description}

Job Levels:
{job_levels}

Languages:
{languages}

Categories:
{keys}

Duration:
{duration}

Remote Testing Support:
{remote}

Adaptive/IRT Support:
{adaptive}
"""

    return search_text.strip()


def preprocess_catalog():
    """
    Loads raw SHL catalog,
    creates retrieval-optimized text,
    and saves processed catalog.
    """

    print("Loading raw catalog...")

    with open(INPUT_PATH, "r", encoding="utf-8") as f:
        catalog = json.load(f)

    processed_data = []

    print(f"Processing {len(catalog)} assessments...\n")

    for item in catalog:

        processed_item = {
            "entity_id": item.get("entity_id"),
            "name": item.get("name"),
            "url": item.get("link"),
            "description": item.get("description"),
            "search_text": build_search_text(item),

            # metadata for filtering
            "metadata": {
                "job_levels": item.get("job_levels", []),
                "languages": item.get("languages", []),
                "duration": item.get("duration", ""),
                "remote": item.get("remote", ""),
                "adaptive": item.get("adaptive", ""),
                "keys": item.get("keys", [])
            }
        }

        processed_data.append(processed_item)

    # create data folder if missing
    os.makedirs("../data", exist_ok=True)

    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(processed_data, f, indent=2, ensure_ascii=False)

    print("Preprocessing completed successfully!")
    print(f"Saved processed catalog to:\n{OUTPUT_PATH}")
    print(f"Total processed assessments: {len(processed_data)}")


if __name__ == "__main__":
    preprocess_catalog()