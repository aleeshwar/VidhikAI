from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"

LEGAL_DATASET = (
    DATA_DIR
    / "legal_dataset"
    / "sample_dataset.txt"
)

UPLOAD_DIR = (
    DATA_DIR
    / "uploaded_docs"
)

UPLOAD_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# Gemini

GEMINI_API_KEY = os.getenv(
    "GEMINI_API_KEY"
)