from functools import lru_cache
import os

from google import genai
from google.genai import types

from config import GEMINI_API_KEY


@lru_cache(maxsize=1)
def get_client():
    if not GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured")
    return genai.Client(api_key=GEMINI_API_KEY, http_options=types.HttpOptions(timeout=30_000))


def generate(prompt):
    response = get_client().models.generate_content(
        model=os.environ.get("GEMINI_MODEL", "gemini-3.8-flash"),
        contents=prompt,
    )
    if not response.text:
        raise RuntimeError("Gemini returned no text")
    return response.text
