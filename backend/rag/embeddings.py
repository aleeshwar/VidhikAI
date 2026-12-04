from functools import lru_cache

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
LEGAL_EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=2)
def get_model(name):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(name)

def encode_text(texts, model=EMBEDDING_MODEL):

    if isinstance(texts, str):
        texts = [texts]
    embeddings = get_model(model).encode(
        texts,
        # show_progress_bar=True,
        convert_to_numpy=True
    )

    return embeddings
