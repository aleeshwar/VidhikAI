"""Reviewed starter answers and their primary sources for Consult."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class LegalGuide:
    questions: tuple[str, ...]
    title: str
    url: str
    answer: str
    topic: str

    def source(self, position=1):
        return {
            "id": f"S{position}", "title": self.title, "url": self.url,
            "excerpt": self.answer.rsplit(" [S1]", 1)[0],
        }


SUCCESSION_ACT = (
    "https://upload.indiacode.nic.in/view-casepdf"
    "?id=AC_CEN_3_20_00058_192539_1523349789879&type=act"
)

GUIDES = (
    LegalGuide(
        ("How do I create a valid will?", "How do I make a will?",
         "How do I write a valid will?", "What makes a will valid?"),
        "Indian Succession Act, 1925 · Sections 57–59, 61 and 63",
        SUCCESSION_ACT + "#page=29",
        """### Making an ordinary will in India

Where these provisions apply:

1. **Capacity.** The person making the will must be of sound mind and must have reached majority (Section 59).
2. **Free choice.** A will or provision caused by fraud, coercion, or pressure that overrides the person's free choice is void (Section 61).
3. **Signature.** The person making the will signs or marks it with the intention of giving effect to it as a will. Someone else may sign in their presence and at their direction (Section 63).
4. **Witnesses.** At least two witnesses must each see the signing or receive the required personal acknowledgment. Each witness must sign in the presence of the person making the will. The witnesses may sign at different times (Section 63).

Sections 57–58 govern when these provisions apply. Personal law can affect the requirements, and special rules apply to privileged wills. [S1]""",
        r"\b(?:testamentary|testator|succession act|(?:valid|ordinary|privileged|written) wills?|will witnesses)\b",
    ),
    LegalGuide(
        ("How long does an RTI reply take?", "What is the RTI response deadline?",
         "What is the time limit for an RTI reply?"),
        "Right to Information Act, 2005 · Section 7",
        "https://www.indiacode.nic.in/bitstream/123456789/18971/1/"
        "rti_act%2C_2005_%28amended%29-english_version_22_pages.pdf#page=7",
        """### RTI response deadline

Under Section 7, a public information officer generally has **30 days from receipt** to provide the information or reject the request. If the request concerns a person's life or liberty, the information must be provided within **48 hours**. Failure to respond in time is treated as a refusal. When the officer requests an additional fee, the interval between sending that notice and payment is excluded from the 30-day calculation. [S1]""",
        r"\b(?:rti|right to information)\b",
    ),
    LegalGuide(
        ("What is the deadline for filing a consumer complaint?",
         "What is the limitation period for a consumer complaint?"),
        "Consumer Protection Act, 2019 · Section 69",
        "https://www.indiacode.nic.in/bitstream/123456789/15256/5/A2019-35.pdf#page=28",
        """### Time limit for a consumer complaint

Under Section 69, the usual deadline for filing before a Consumer Commission is **two years from the date the cause of action arose**. A Commission can accept a late complaint if you show sufficient cause for the delay and the Commission records its reasons for allowing it. [S1]""",
        r"\bconsumer (?:complaints?|commissions?|protection act)\b",
    ),
)


def normalize(question):
    words = re.findall(r"\w+", question.casefold())
    if words[-2:] == ["in", "india"]:
        words = words[:-2]
    return " ".join(words)


GUIDE_BY_QUESTION = {
    normalize(question): guide for guide in GUIDES for question in guide.questions
}


def find_guide(question):
    return GUIDE_BY_QUESTION.get(normalize(question))


def related_sources(question):
    matching = [guide for guide in GUIDES if re.search(guide.topic, question, re.IGNORECASE)]
    return [guide.source(position) for position, guide in enumerate(matching, start=1)]
