"""Turns text into vectors with fastembed (small ONNX model, CPU only)."""

from functools import lru_cache

from fastembed import TextEmbedding
from langchain_core.embeddings import Embeddings

from shared.config import EMBEDDING_MODEL, MODEL_CACHE_DIR

# The BGE authors recommend this prefix for short questions (not for documents).
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


@lru_cache(maxsize=1)
def load_model() -> TextEmbedding:
    """Load the model once. The first call downloads about 65 MB."""
    return TextEmbedding(EMBEDDING_MODEL, cache_dir=str(MODEL_CACHE_DIR))


class FastEmbedEmbeddings(Embeddings):
    """Small adapter: LangChain expects these two method names."""

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        # A small batch keeps memory low, which matters on free hosting.
        return [vector.tolist() for vector in load_model().embed(texts, batch_size=16)]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([QUERY_PREFIX + text])[0]
