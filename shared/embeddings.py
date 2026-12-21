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
        # Texts in a batch are padded to the longest one, so grouping similar lengths
        # saves work. A small batch keeps memory low, which matters on free hosting.
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        vectors = load_model().embed([texts[i] for i in order], batch_size=16)
        # Put the vectors back in the original order.
        by_position = dict(zip(order, vectors, strict=True))
        return [by_position[i].tolist() for i in range(len(texts))]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([QUERY_PREFIX + text])[0]
