import os
import json
import pickle
import faiss
import numpy as np

from rag.embeddings import LEGAL_EMBEDDING_MODEL, encode_text
from utils.text_cleaner import clean_text

SCRIPT_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

DATASET = os.path.join(
    SCRIPT_DIR,
    "data",
    "legal_dataset",
    "train.jsonl"
)

INDEX_FILE = os.path.join(
    SCRIPT_DIR,
    "vectorstore",
    "legal_faiss",
    "index.faiss"
)

DOCS_FILE = os.path.join(
    SCRIPT_DIR,
    "vectorstore",
    "legal_faiss",
    "docs.pkl"
)

os.makedirs(
    os.path.dirname(INDEX_FILE),
    exist_ok=True
)

print("Loading dataset...")

with open(DATASET, "r", encoding="utf-8") as f:
    data = json.load(f)

documents = []

for item in data:

    instruction = clean_text(
        item.get("Instruction", "")
    )

    response = clean_text(
        item.get("Response", "")
    )

    if not instruction or not response:
        continue

    document = f"""
Question:
{instruction}

Answer:
{response}
"""

    documents.append(document)

print(f"Documents loaded: {len(documents)}")

# Uncomment for testing first
# documents = documents[:10000]

# print("Sample document:\n")
# print(documents[0][:500])

print("\nGenerating embeddings...")

embeddings = encode_text(
    documents, model=LEGAL_EMBEDDING_MODEL
)

embeddings = np.array(
    embeddings,
    dtype=np.float32
)

print(
    f"Embeddings shape: {embeddings.shape}"
)

dimension = embeddings.shape[1]

faiss.normalize_L2(
    embeddings
)

index = faiss.IndexFlatIP(
    dimension
)

index.add(
    embeddings
)

print("Saving FAISS index...")

faiss.write_index(
    index,
    INDEX_FILE
)

with open(
    DOCS_FILE,
    "wb"
) as f:
    pickle.dump(
        documents,
        f
    )

print("\nFAISS index created successfully!")
print(f"Index: {INDEX_FILE}")
print(f"Docs: {DOCS_FILE}")