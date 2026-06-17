from fastapi import APIRouter
from pydantic import BaseModel

from rag.retriever import retrieve
from rag.generator import generate_answer

router = APIRouter()

class QueryRequest(BaseModel):
    query: str

@router.post("/chat")
def chat(data: QueryRequest):

    contexts = retrieve(data.query)

    answer = generate_answer(
        data.query,
        contexts
    )

    return {
        "query": data.query,
        "contexts": contexts,
        "answer": answer
    }