from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer(
    "BAAI/bge-small-en-v1.5"
)

def encode_text(texts):

    if isinstance(texts, str):
        texts = [texts]
    embeddings = embedding_model.encode(
        texts,
        # show_progress_bar=True,
        convert_to_numpy=True
    )

    return embeddings
