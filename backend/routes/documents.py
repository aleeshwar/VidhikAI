import io
import json
import uuid

import fitz
import numpy as np
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field

from rag.embeddings import EMBEDDING_MODEL, encode_text
from rag.generator import generate_answer
from routes.auth import require_session
from storage import database
from utils.chunker import chunk_text

router = APIRouter()
MAX_BYTES = 10 * 1024 * 1024
MAX_PAGES = 300
MAX_CHARACTERS = 400_000


class DocumentQuestion(BaseModel):
    query: str = Field(min_length=1, max_length=2000)


def extract_passages(pdf):
    try:
        with fitz.open(stream=pdf, filetype="pdf") as document:
            if not document.is_pdf or document.needs_pass:
                raise HTTPException(422, "Choose a readable, unencrypted PDF.")
            if len(document) > MAX_PAGES:
                raise HTTPException(422, f"PDFs can contain up to {MAX_PAGES} pages.")
            passages = []
            character_count = 0
            for number, page in enumerate(document, start=1):
                page_text = " ".join(page.get_text().split())
                character_count += len(page_text)
                if character_count > MAX_CHARACTERS:
                    raise HTTPException(422, "This PDF has too much text to index.")
                passages.extend({"page": number, "text": chunk} for chunk in chunk_text(page_text))
    except (RuntimeError, ValueError):
        raise HTTPException(422, "The PDF could not be read.") from None
    if not passages:
        raise HTTPException(422, "This PDF has no searchable text. Use a text-based PDF.")
    return passages


def normalized_embeddings(texts):
    vectors = np.asarray(encode_text(texts), dtype=np.float32)
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)


def owned_document(document_id, owner, columns):
    with database() as db:
        document = db.execute(
            f"SELECT {columns} FROM documents WHERE id = ? AND owner = ?", (document_id, owner)
        ).fetchone()
    if document is None:
        raise HTTPException(404, "Document not found.")
    return document


@router.post("/upload", status_code=201)
def upload_document(file: UploadFile = File(...), session=Depends(require_session)):
    filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1].strip()
    if not filename.lower().endswith(".pdf") or len(filename) > 255:
        raise HTTPException(422, "Choose a PDF file with a valid filename.")
    pdf = file.file.read(MAX_BYTES + 1)
    if len(pdf) > MAX_BYTES:
        raise HTTPException(413, "PDFs can be up to 10 MB.")
    passages = extract_passages(pdf)
    embeddings = io.BytesIO()
    np.save(embeddings, normalized_embeddings([passage["text"] for passage in passages]), allow_pickle=False)
    document_id = uuid.uuid4().hex
    with database() as db:
        db.execute(
            "INSERT INTO documents VALUES (?, ?, ?, ?, ?, ?, ?)",
            (document_id, session["email"], filename, pdf, json.dumps(passages),
             embeddings.getvalue(), EMBEDDING_MODEL),
        )
    return {"id": document_id, "filename": filename}


@router.get("/documents")
def list_documents(session=Depends(require_session)):
    with database() as db:
        return [
            dict(row) for row in db.execute(
                "SELECT id, filename FROM documents WHERE owner = ? ORDER BY rowid DESC",
                (session["email"],),
            )
        ]


@router.delete("/documents/{document_id}", status_code=204)
def delete_document(document_id: str, session=Depends(require_session)):
    with database() as db:
        result = db.execute(
            "DELETE FROM documents WHERE id = ? AND owner = ?", (document_id, session["email"])
        )
        if not result.rowcount:
            raise HTTPException(404, "Document not found.")
    return Response(status_code=204)


@router.get("/documents/{document_id}/pdf")
def get_pdf(document_id: str, session=Depends(require_session)):
    document = owned_document(document_id, session["email"], "pdf")
    return Response(document["pdf"], media_type="application/pdf", headers={
        "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
    })


@router.post("/documents/{document_id}/query")
def query_document(document_id: str, data: DocumentQuestion, session=Depends(require_session)):
    question = data.query.strip()
    if not question:
        raise HTTPException(422, "Enter a question.")
    document = owned_document(document_id, session["email"], "filename, passages, embeddings, embedding_model")
    if document["embedding_model"] != EMBEDDING_MODEL:
        raise HTTPException(409, "Upload this PDF again to index it with the current model.")
    passages = json.loads(document["passages"])
    vectors = np.load(io.BytesIO(document["embeddings"]), allow_pickle=False)
    scores = vectors @ normalized_embeddings([question])[0]
    results = np.argsort(-scores)[:5]
    sources = [
        {"id": f"S{rank}", "filename": document["filename"], **passages[index]}
        for rank, index in enumerate(results, start=1)
    ]
    contexts = [f"[{source['id']}] Page {source['page']}\n{source['text']}" for source in sources]
    return {"answer": generate_answer(question, contexts, document=True), "sources": sources}
