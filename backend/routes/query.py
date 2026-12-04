import logging
import re
from typing import Annotated

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, StringConstraints

from rag.legal_guides import find_guide, related_sources

router = APIRouter()
logger = logging.getLogger(__name__)
NO_SUPPORT = (
    "I couldn't find enough support in the Indian law sources available to Consult. "
    "Try including the name of the Act, section, court decision, or state if you know it."
)


class QueryRequest(BaseModel):
    query: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]


@router.post("/chat")
def chat(data: QueryRequest):
    guide = find_guide(data.query)
    if guide:
        return {
            "query": data.query,
            "contexts": [guide.answer],
            "answer": guide.answer,
            "sources": [guide.source()],
        }

    try:
        from rag.retriever import retrieve

        contexts = retrieve(data.query)
    except Exception:
        logger.exception("Consult retrieval failed")
        raise HTTPException(503, "Consult's search is temporarily unavailable. Try again shortly.") from None

    sources = related_sources(data.query)
    sources.extend(
        {"id": f"S{position}", "title": "Indexed legal Q&A", "excerpt": excerpt}
        for position, excerpt in enumerate(contexts, start=len(sources) + 1)
    )
    answer = NO_SUPPORT
    cited = []
    if sources:
        try:
            from rag.generator import generate_answer

            prompt_context = [f"[{source['id']}] {source['title']}\n{source['excerpt']}" for source in sources]
            generated = generate_answer(data.query, prompt_context).strip()
        except Exception:
            logger.exception("Consult generation failed")
            raise HTTPException(503, "Consult's answer service is temporarily unavailable. Try again shortly.") from None

        cited_ids = set(re.findall(r"\[(S\d+)\]", generated))
        cited = [source for source in sources if source["id"] in cited_ids]
        if generated == "OUT_OF_SCOPE":
            answer = "Consult answers questions about Indian law. Ask about an Indian Act, legal right, or court procedure."
        elif cited_ids and len(cited_ids) == len(cited):
            answer = generated

    return {"query": data.query, "contexts": contexts, "answer": answer, "sources": cited}
