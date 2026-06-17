import os
import google.generativeai as genai

from config import *

genai.configure(
    api_key=os.getenv(
        "GEMINI_API_KEY"
    )
)

model = genai.GenerativeModel(
    "gemini-2.5-flash"
)

def generate(prompt):

    response = model.generate_content(
        prompt
    )

    return response.text