from langchain_core.documents import Document
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter

from shared.config import CHUNK_OVERLAP, CHUNK_SIZE

HEADINGS = [("#", "h1"), ("##", "h2"), ("###", "h3")]


def split_by_headings(text: str) -> list[tuple[str, str]]:
    sections = MarkdownHeaderTextSplitter(HEADINGS).split_text(text)
    return [(" > ".join(section.metadata.values()), section.page_content) for section in sections]


def split_into_sections(text: str, source: str) -> list[tuple[str, str]]:
    if source.lower().endswith(".md"):
        return split_by_headings(text)
    if source.lower().endswith(".csv"):
        return [("", row) for row in text.splitlines()]
    return [("", text)]


def split_document(text: str, source: str) -> list[Document]:
    file_name = source.split("/")[-1]
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)

    chunks = []
    for heading, section_text in split_into_sections(text, source):
        label = f"{file_name} - {heading}" if heading else file_name
        for piece in splitter.split_text(section_text):
            metadata = {"source": source, "file_name": file_name}
            chunks.append(Document(page_content=f"{label}\n{piece}", metadata=metadata))
    return chunks
