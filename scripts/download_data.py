import requests
import json
import re
import os

url = "https://tcp-us-prod-rnd.shl.com/voiceRater/shl-ai-hiring/shl_product_catalog.json"

response = requests.get(url)

# Get raw text
raw_text = response.text

# Remove problematic control characters
clean_text = re.sub(r'[\x00-\x1F\x7F]', '', raw_text)

# Convert to Python object
data = json.loads(clean_text)

# Save cleaned JSON
with open("../data/shl_catalog.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"Downloaded and saved {len(data)} assessments successfully!")