import faiss
import numpy as np

from rag.embeddings import LEGAL_EMBEDDING_MODEL, encode_text
from rag.vectorstore import load_index


def retrieve(query, top_k=5):
    index, docs = load_index()
    query_vector = np.asarray(encode_text([query], model=LEGAL_EMBEDDING_MODEL), dtype=np.float32)
    faiss.normalize_L2(query_vector)
    _, indices = index.search(query_vector, top_k)
    return [docs[i] for i in indices[0] if 0 <= i < len(docs)]
