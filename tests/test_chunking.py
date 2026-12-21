from shared.chunking import split_document
from shared.config import CHUNK_SIZE


def test_markdown_is_split_at_headings():
    chunks = split_document("# Pay\nmonthly\n## Bonus\nyearly", "hr/pay.md")
    assert [chunk.page_content for chunk in chunks] == ["pay.md - Pay\nmonthly", "pay.md - Pay > Bonus\nyearly"]


def test_long_text_is_cut_to_size():
    chunks = split_document("word " * 1000, "long.txt")
    assert len(chunks) > 1
    # The label ("long.txt" and a line break) is added on top of the chunk size.
    assert all(len(chunk.page_content) <= CHUNK_SIZE + len("long.txt\n") for chunk in chunks)


def test_neighbouring_chunks_overlap():
    words = " ".join(f"w{number}" for number in range(400))
    first, second = split_document(words, "a.txt")[:2]
    assert first.page_content.split()[-1] in second.page_content.split()


def test_each_csv_row_is_one_chunk():
    chunks = split_document("city: Austin, desks: 14\ncity: Denver, desks: 6", "offices.csv")
    assert len(chunks) == 2


def test_metadata_has_source_and_file_name():
    [chunk] = split_document("text", "company/about.txt")
    assert chunk.metadata == {"source": "company/about.txt", "file_name": "about.txt"}
