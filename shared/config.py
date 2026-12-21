"""All settings in one place, so nothing is hardcoded elsewhere."""

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"
# Keep the model inside the project. The default is the system temp folder,
# which gets cleaned, so the model would be downloaded again.
MODEL_CACHE_DIR = PROJECT_ROOT / "model_cache"

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
# Groq retired the Llama 3.x models in August 2026. These are its suggested replacements.
ANSWER_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
JUDGE_MODEL = "openai/gpt-oss-20b"  # smaller model, used only by the evaluation

CHUNK_SIZE = 800  # characters, roughly 200 tokens
CHUNK_OVERLAP = 100  # repeated text, so a sentence on a boundary is not lost
TOP_K = 5
MIN_SCORE = 0.6  # ignore chunks less similar than this. Chosen with eval/tune_cutoff.py
