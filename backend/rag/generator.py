from rag.prompts import LEGAL_PROMPT
from models.model_loader import generate

LEGAL_KEYWORDS = [
    "law",
    "legal",
    "constitution",
    "constitutional",
    "court",
    "judge",
    "judgment",
    "judgement",
    "article",
    "section",
    "act",
    "rule",
    "petition",
    "appeal",
    "rights",
    "ipc",
    "bns",
    "crpc",
    "cpc",
    "contract",
    "advocate",
    "bail",
    "fir",
    "writ"
]

def generate_answer(
    question,
    contexts
):

    question_lower = question.lower()

    if not any(
        keyword in question_lower
        for keyword in LEGAL_KEYWORDS
    ):
        return (
            "I can only assist with legal and constitutional questions."
        )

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