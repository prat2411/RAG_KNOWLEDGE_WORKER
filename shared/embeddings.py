from functools import lru_cache

from fastembed import TextEmbedding
from langchain_core.embeddings import Embeddings

from shared.config import EMBEDDING_MODEL, MODEL_CACHE_DIR

QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


@lru_cache(maxsize=1)
def load_model() -> TextEmbedding:
    return TextEmbedding(EMBEDDING_MODEL, cache_dir=str(MODEL_CACHE_DIR))


class FastEmbedEmbeddings(Embeddings):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        vectors = load_model().embed([texts[i] for i in order], batch_size=16)
        by_position = dict(zip(order, vectors, strict=True))
        return [by_position[i].tolist() for i in range(len(texts))]

    def embed_query(self, text: str) -> list[float]:
        return self.embed_documents([QUERY_PREFIX + text])[0]
