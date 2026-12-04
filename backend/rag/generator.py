from rag.prompts import DOCUMENT_PROMPT, LEGAL_PROMPT
from models.model_loader import generate


def generate_answer(
    question,
    contexts,
    *,
    document=False,
):

    context = "\n\n".join(
        contexts
    )

    template = DOCUMENT_PROMPT if document else LEGAL_PROMPT
    prompt = template.format(
        context=context,
        question=question
    )

    return generate(
        prompt
    )
