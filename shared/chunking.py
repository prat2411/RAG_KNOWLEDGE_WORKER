"""Cuts documents into small chunks that can be searched one by one.

Why not semantic chunking? It runs an embedding model over every sentence to find
topic changes, which is slower. Our Markdown files already have headings, and
those mark the topic changes for free.
"""

from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from shared.config import CHUNK_OVERLAP, CHUNK_SIZE

HEADINGS = [("#", "h1"), ("##", "h2"), ("###", "h3")]


def split_by_headings(text: str) -> list[tuple[str, str]]:
    """Split Markdown into (heading path, section text) pairs."""
    sections = MarkdownHeaderTextSplitter(HEADINGS).split_text(text)
    return [(" > ".join(section.metadata.values()), section.page_content) for section in sections]


def split_document(text: str, source: str) -> list[Document]:
    """Turn one file into chunks. Long sections are cut again by size."""
    file_name = source.split("/")[-1]
    sections = split_by_headings(text) if source.lower().endswith(".md") else [("", text)]
    # "Recursive" = try to cut at paragraphs first, then lines, then words.
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

    chunks = []
    for heading, section_text in sections:
        # Put the file name and heading into the text itself. A chunk saying
        # "pays $10,000 per month" is useless for search unless it also says
        # which contract it came from.
        label = f"{file_name} - {heading}" if heading else file_name
        for piece in splitter.split_text(section_text):
            metadata = {"source": source, "file_name": file_name}
            chunks.append(Document(page_content=f"{label}\n{piece}", metadata=metadata))
    return chunks
