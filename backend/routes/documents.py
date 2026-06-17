from fastapi import APIRouter

from rag.retriever import retrieve_uploaded
from rag.generator import generate_answer

router = APIRouter()


@router.get("/documents/query")
def query_document(query: str):

    contexts = retrieve_uploaded(query)

    answer = generate_answer(
        query,
        contexts
    )

    return {
        "query": query,
        "answer": answer,
        "contexts": contexts
    }