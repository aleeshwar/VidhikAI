from langchain_community.document_loaders import (
    TextLoader,
    PyMuPDFLoader,
    UnstructuredWordDocumentLoader
)

def load_document(path):

    if path.endswith(".pdf"):
        loader = PyMuPDFLoader(path)

    elif path.endswith(".txt"):
        loader = TextLoader(path)

    elif path.endswith(".docx"):
        loader = UnstructuredWordDocumentLoader(path)

    else:
        raise ValueError(
            "Unsupported file type"
        )

    return loader.load()