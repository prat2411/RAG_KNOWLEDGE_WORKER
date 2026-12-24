import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
CHROMA_DIR = PROJECT_ROOT / "chroma_db"
MODEL_CACHE_DIR = PROJECT_ROOT / "model_cache"

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"
ANSWER_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
JUDGE_MODEL = "openai/gpt-oss-20b"

CHUNK_SIZE = 800
CHUNK_OVERLAP = 100
TOP_K = 5
MIN_SCORE = 0.6
