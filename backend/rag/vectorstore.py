import pickle
from pathlib import Path

import faiss

LEGAL_STORE = Path(__file__).resolve().parents[1] / "vectorstore" / "legal_faiss"


def load_index():
    index = faiss.read_index(str(LEGAL_STORE / "index.faiss"))
    with (LEGAL_STORE / "docs.pkl").open("rb") as f:
        docs = pickle.load(f)
    return index, docs
