"""Keeps the vector index in step with the files in data/."""

import hashlib
import logging
from pathlib import Path
from threading import Lock

from langchain_chroma import Chroma

from shared.chunking import split_document
from shared.config import DATA_DIR
from shared.loaders import find_files, load_file
from shared.vector_store import get_store

# Two people opening the app at once must not build the index twice.
ingest_lock = Lock()


def file_hash(path: Path) -> str:
    """A fingerprint of the content: it changes if even one character changes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def indexed_hashes(store: Chroma) -> dict[str, str]:
    """Return {source: hash} for the files already in the index."""
    rows = store.get(include=["metadatas"])["metadatas"]
    return {row["source"]: row["hash"] for row in rows}


def ingest(folder: Path = DATA_DIR, store: Chroma | None = None) -> dict:
    """Index new and changed files, skip unchanged ones, and remove deleted ones."""
    store = store or get_store()
    summary = {"indexed": 0, "skipped": 0, "removed": 0, "failed": []}
    new_chunks = []

    with ingest_lock:
        known = indexed_hashes(store)
        files = {path.relative_to(folder).as_posix(): path for path in find_files(folder)}

        for source in known.keys() - files.keys():
            store.delete(where={"source": source})
            summary["removed"] += 1

        for source, path in files.items():
            digest = file_hash(path)
            if known.get(source) == digest:
                summary["skipped"] += 1
                continue
            try:
                chunks = split_document(load_file(path), source)
            except Exception as error:
                # One broken file must not stop the others from being indexed.
                logging.warning("Could not read %s: %s", source, error)
                chunks = []
            if source in known:
                store.delete(where={"source": source})
            if not chunks:  # unreadable, or no text (for example a scanned PDF)
                summary["failed"].append(source)
                continue
            for chunk in chunks:
                chunk.metadata["hash"] = digest
            new_chunks.extend(chunks)
            summary["indexed"] += 1

        # One big call is much faster than one small call per file.
        if new_chunks:
            store.add_documents(new_chunks)
    return summary


def reset_index(folder: Path = DATA_DIR, store: Chroma | None = None) -> dict:
    """Empty the index and build it again from the files."""
    store = store or get_store()
    store.reset_collection()
    return ingest(folder, store)
