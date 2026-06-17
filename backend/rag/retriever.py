import os
import faiss
import numpy as np

from rag.embeddings import encode_text
from rag.vectorstore import (
    load_index,
    load_uploaded_index
)


def retrieve_legal(query, top_k=5):

    index, docs = load_index()

    query_vector = encode_text([query])

    query_vector = np.array(
        query_vector,
        dtype=np.float32
    )
    faiss.normalize_L2(
        query_vector
    )

    D, I = index.search(
        query_vector,
        top_k
    )

    return [
        docs[i]
        for i in I[0]
        if i < len(docs)
    ]


def retrieve_uploaded(query, top_k=5):

    uploaded_index = os.path.join(
        "vectorstore",
        "uploaded_faiss",
        "index.faiss"
    )

    if not os.path.exists(uploaded_index):
        return []

    index, docs = load_uploaded_index()

    query_vector = encode_text([query])

    query_vector = np.array(
        query_vector,
        dtype=np.float32
    )

    faiss.normalize_L2(
        query_vector
    )

    D, I = index.search(
        query_vector,
        top_k
    )

    return [
        docs[i]
        for i in I[0]
        if i < len(docs)
    ]


def retrieve(query, top_k=5):

    legal_contexts = retrieve_legal(
        query,
        top_k
    )

    uploaded_contexts = retrieve_uploaded(
        query,
        top_k
    )

    return (
        legal_contexts +
        uploaded_contexts
    )
