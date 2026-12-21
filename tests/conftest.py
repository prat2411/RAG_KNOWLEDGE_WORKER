"""Shared test helpers. No test uses the internet, Groq or the real model."""

import re
import zlib

import pytest
from langchain_core.embeddings import Embeddings

from shared import rag_logic
from shared.vector_store import open_store


class FakeEmbeddings(Embeddings):
    """Counts words instead of running the model: same words = similar vectors."""

    def embed_query(self, text: str) -> list[float]:
        vector = [0.001] * 512
        for word in re.findall(r"[a-z0-9]+", text.lower()):
            # crc32 always gives the same number, unlike Python's hash().
            vector[zlib.crc32(word.encode()) % 512] += 1
        return vector

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed_query(text) for text in texts]


@pytest.fixture
def store(tmp_path):
    """An empty vector store in a temporary folder."""
    return open_store(tmp_path / "chroma", FakeEmbeddings())


@pytest.fixture
def docs(tmp_path):
    """A folder with two small documents."""
    folder = tmp_path / "docs"
    folder.mkdir()
    (folder / "leave.md").write_text("# Leave\nannual leave is 24 days", encoding="utf-8")
    (folder / "pets.txt").write_text("dogs are welcome in the office", encoding="utf-8")
    return folder


@pytest.fixture(autouse=True)
def empty_cache():
    """Start every test without remembered answers."""
    rag_logic.answer_cache.clear()
