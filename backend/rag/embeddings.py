from sentence_transformers import SentenceTransformer
import numpy as np

embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

def encode_text(texts):

    if isinstance(texts, str):
        texts = [texts]

    embeddings = embedding_model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return np.array(
        embeddings,
        dtype=np.float32
    )


def encode_query(query):

    embedding = embedding_model.encode(
        query,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return np.array(
        [embedding],
        dtype=np.float32
    )
