import json
import os
import pickle

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from tqdm import tqdm


# =========================
# PATH CONFIG
# =========================

INPUT_PATH = "../data/processed_catalog.json"

VECTORSTORE_DIR = "../vectorstore"

FAISS_INDEX_PATH = os.path.join(VECTORSTORE_DIR, "faiss_index.bin")
METADATA_PATH = os.path.join(VECTORSTORE_DIR, "metadata.pkl")


# =========================
# LOAD EMBEDDING MODEL
# =========================

print("Loading embedding model...")

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

print("Embedding model loaded successfully!\n")


# =========================
# LOAD PROCESSED DATA
# =========================

print("Loading processed catalog...")

with open(INPUT_PATH, "r", encoding="utf-8") as f:
    catalog = json.load(f)

print(f"Loaded {len(catalog)} assessments.\n")


# =========================
# GENERATE EMBEDDINGS
# =========================

texts = [item["search_text"] for item in catalog]

print("Generating embeddings...\n")

embeddings = model.encode(
    texts,
    show_progress_bar=True,
    convert_to_numpy=True
)

print("\nEmbeddings generated successfully!")


# =========================
# NORMALIZE EMBEDDINGS
# =========================
# Important for cosine similarity

faiss.normalize_L2(embeddings)

dimension = embeddings.shape[1]

print(f"\nEmbedding dimension: {dimension}")


# =========================
# CREATE FAISS INDEX
# =========================
# IndexFlatIP works well with normalized vectors
# Inner Product == Cosine Similarity after normalization

print("\nCreating FAISS index...")

index = faiss.IndexFlatIP(dimension)

index.add(embeddings)

print(f"FAISS index created with {index.ntotal} vectors.\n")


# =========================
# SAVE INDEX
# =========================

os.makedirs(VECTORSTORE_DIR, exist_ok=True)

faiss.write_index(index, FAISS_INDEX_PATH)

print(f"FAISS index saved to:\n{FAISS_INDEX_PATH}")


# =========================
# SAVE METADATA
# =========================
# We save original catalog data separately
# because FAISS only stores vectors

with open(METADATA_PATH, "wb") as f:
    pickle.dump(catalog, f)

print(f"\nMetadata saved to:\n{METADATA_PATH}")


# =========================
# COMPLETED
# =========================

print("\n===================================")
print("VECTOR INDEX BUILD COMPLETED")
print("===================================")

print(f"\nTotal indexed assessments: {len(catalog)}")