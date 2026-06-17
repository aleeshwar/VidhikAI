import os
import pickle
import faiss
import numpy as np

from rag.embeddings import encode_text

from utils.pdf_parser import extract_pdf_text
from utils.text_cleaner import clean_text
from utils.chunker import chunk_text


LEGAL_INDEX = os.path.join(
    "vectorstore",
    "legal_faiss",
    "index.faiss"
)

LEGAL_DOCS = os.path.join(
    "vectorstore",
    "legal_faiss",
    "docs.pkl"
)

UPLOADED_INDEX = os.path.join(
    "vectorstore",
    "uploaded_faiss",
    "index.faiss"
)

UPLOADED_DOCS = os.path.join(
    "vectorstore",
    "uploaded_faiss",
    "docs.pkl"
)


def load_index():

    index = faiss.read_index(
        LEGAL_INDEX
    )

    with open(
        LEGAL_DOCS,
        "rb"
    ) as f:

        docs = pickle.load(f)

    return index, docs


def load_uploaded_index():

    index = faiss.read_index(
        UPLOADED_INDEX
    )

    with open(
        UPLOADED_DOCS,
        "rb"
    ) as f:

        docs = pickle.load(f)

    return index, docs


def create_uploaded_index(
    pdf_path
):

    print("Reading PDF...")

    text = extract_pdf_text(
        pdf_path
    )

    print("Cleaning text...")

    text = clean_text(
        text
    )

    print("Chunking text...")

    chunks = chunk_text(
        text,
        chunk_size=1000,
        overlap=200
    )
    

    print(
        f"Chunks created: {len(chunks)}"
    )

    print("Generating embeddings...")

    embeddings = encode_text(
        chunks
    )

    embeddings = np.array(
        embeddings,
        dtype=np.float32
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

    os.makedirs(
        os.path.dirname(
            UPLOADED_INDEX
        ),
        exist_ok=True
    )

    print("Saving FAISS index...")

    faiss.write_index(
        index,
        UPLOADED_INDEX
    )

    with open(
        UPLOADED_DOCS,
        "wb"
    ) as f:

        pickle.dump(
            chunks,
            f
        )

    print(
        "Uploaded document indexed successfully"
    )