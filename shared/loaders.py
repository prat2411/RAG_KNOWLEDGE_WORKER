"""Reads files from disk and returns their text."""

from pathlib import Path


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


# File extension -> function that reads it. To support a new format, add one line.
LOADERS = {
    ".md": load_text,
    ".txt": load_text,
}


def load_file(path: Path) -> str:
    """Return the text of one file."""
    loader = LOADERS.get(path.suffix.lower())
    if loader is None:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    return loader(path)


def find_files(folder: Path) -> list[Path]:
    """List every supported file in the folder and its subfolders."""
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in LOADERS)
