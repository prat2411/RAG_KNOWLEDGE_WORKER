from functools import lru_cache

from chromadb.config import Settings
from langchain_chroma import Chroma

from shared.config import CHROMA_DIR
from shared.embeddings import FastEmbedEmbeddings


def open_store(folder=CHROMA_DIR, embeddings=None) -> Chroma:
    return Chroma(
        collection_name="knowledge",
        embedding_function=embeddings or FastEmbedEmbeddings(),
        persist_directory=str(folder),
        collection_metadata={"hnsw:space": "cosine"},
        client_settings=Settings(anonymized_telemetry=False, is_persistent=True),
    )


@lru_cache(maxsize=1)
def get_store() -> Chroma:
    return open_store()
