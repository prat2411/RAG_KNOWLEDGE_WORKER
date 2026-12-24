import csv
from pathlib import Path

from docx import Document as WordDocument
from pypdf import PdfReader


def load_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def load_pdf(path: Path) -> str:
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
    with path.open(encoding="utf-8-sig", errors="ignore", newline="") as file:
        rows = csv.DictReader(file)
        return "\n".join(", ".join(f"{name}: {value}" for name, value in row.items()) for row in rows)


LOADERS = {
    ".md": load_text,
    ".txt": load_text,
    ".pdf": load_pdf,
    ".docx": load_docx,
    ".csv": load_csv,
}


def load_file(path: Path) -> str:
    loader = LOADERS.get(path.suffix.lower())
    if loader is None:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    return loader(path)


def find_files(folder: Path) -> list[Path]:
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in LOADERS)
