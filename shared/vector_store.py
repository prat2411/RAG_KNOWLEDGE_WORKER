"""Opens the Chroma vector database."""

from functools import lru_cache

from chromadb.config import Settings
from langchain_chroma import Chroma

from shared.config import CHROMA_DIR
from shared.embeddings import FastEmbedEmbeddings


def open_store(folder=CHROMA_DIR, embeddings=None) -> Chroma:
    """Open the database, creating it if needed. Tests pass their own folder and embeddings."""
    return Chroma(
        collection_name="knowledge",
        embedding_function=embeddings or FastEmbedEmbeddings(),
        persist_directory=str(folder),
        # Cosine compares the direction (meaning) of vectors and ignores their length.
        collection_metadata={"hnsw:space": "cosine"},
        client_settings=Settings(anonymized_telemetry=False, is_persistent=True),
    )


@lru_cache(maxsize=1)
def get_store() -> Chroma:
    """The app's shared store, opened only once."""
    return open_store()
