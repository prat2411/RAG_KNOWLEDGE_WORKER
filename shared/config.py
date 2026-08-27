"""Shared configuration for RAG Knowledge Worker."""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).parent.parent
KNOWLEDGE_BASE_PATH = PROJECT_ROOT / "knowledge_base"
STORE_PATH = PROJECT_ROOT / "rag_store.json"

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# Retrieval settings
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "800"))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", "120"))
TOP_K = int(os.getenv("TOP_K", "4"))

# Server settings
FLASK_PORT = int(os.getenv("FLASK_PORT", "5000"))
STREAMLIT_PORT = int(os.getenv("STREAMLIT_PORT", "8501"))
