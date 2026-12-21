"""Builds the vector index from the files in data/."""

from pathlib import Path

from langchain_chroma import Chroma

from shared.chunking import split_document
from shared.config import DATA_DIR
from shared.loaders import find_files, load_file
from shared.vector_store import get_store


def ingest(folder: Path = DATA_DIR, store: Chroma | None = None) -> int:
    """Index every file and return the number of chunks."""
    store = store or get_store()
    store.reset_collection()
    chunks = []
    for path in find_files(folder):
        # Relative path, so the index works on any machine.
        source = path.relative_to(folder).as_posix()
        chunks.extend(split_document(load_file(path), source))
    if chunks:
        store.add_documents(chunks)
    return len(chunks)
