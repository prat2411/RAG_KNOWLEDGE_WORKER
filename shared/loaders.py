"""Reads files from disk and returns their text."""

import csv
from pathlib import Path

from docx import Document as WordDocument
from pypdf import PdfReader


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def load_pdf(path: Path) -> str:
    # Scanned PDFs are only pictures, so they give no text here (that would need OCR).
    pages = [page.extract_text() or "" for page in PdfReader(path).pages]
    return "\n\n".join(pages)


def load_docx(path: Path) -> str:
    document = WordDocument(str(path))
    lines = [paragraph.text for paragraph in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            lines.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(lines)


def load_csv(path: Path) -> str:
    # Repeat the column names on every row ("city: Austin, staff: 6").
    # Otherwise a chunk from the middle of the file is just values with no meaning.
    with path.open(encoding="utf-8-sig", errors="ignore", newline="") as file:
        rows = csv.DictReader(file)
        return "\n".join(", ".join(f"{name}: {value}" for name, value in row.items()) for row in rows)


# File extension -> function that reads it. To support a new format, add one line.
LOADERS = {
    ".md": load_text,
    ".txt": load_text,
    ".pdf": load_pdf,
    ".docx": load_docx,
    ".csv": load_csv,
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
