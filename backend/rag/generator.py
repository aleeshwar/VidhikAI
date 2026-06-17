from rag.prompts import LEGAL_PROMPT
from models.model_loader import generate


def generate_answer(
    question,
    contexts
):

    question_lower = question.lower()

    context = "\n\n".join(
        contexts
    )

    prompt = LEGAL_PROMPT.format(
        context=context,
        question=question
    )

    return generate(
        prompt
    )
