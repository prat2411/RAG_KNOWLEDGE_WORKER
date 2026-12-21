"""Cuts documents into small chunks that can be searched one by one."""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from shared.config import CHUNK_OVERLAP, CHUNK_SIZE


def split_document(text: str, source: str) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
    file_name = source.split("/")[-1]
    return [
        # The file name goes into the text too. A chunk saying "pays $10,000 per month"
        # is useless for search unless it also says which contract it came from.
        Document(page_content=f"{file_name}\n{piece}", metadata={"source": source, "file_name": file_name})
        for piece in splitter.split_text(text)
    ]
