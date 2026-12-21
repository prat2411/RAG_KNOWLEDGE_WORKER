from shared.ingest import ingest


def sources(store):
    return {row["source"] for row in store.get()["metadatas"]}


def test_unchanged_files_are_skipped(docs, store):
    assert ingest(docs, store)["indexed"] == 2
    assert ingest(docs, store) == {"indexed": 0, "skipped": 2, "removed": 0, "failed": []}


def test_changed_file_replaces_its_old_chunks(docs, store):
    ingest(docs, store)
    (docs / "pets.txt").write_text("only cats are welcome", encoding="utf-8")
    assert ingest(docs, store)["indexed"] == 1
    text = " ".join(store.get()["documents"])
    assert "cats" in text and "dogs" not in text


def test_deleted_file_leaves_the_index(docs, store):
    ingest(docs, store)
    (docs / "pets.txt").unlink()
    assert ingest(docs, store)["removed"] == 1
    assert sources(store) == {"leave.md"}


def test_broken_file_does_not_stop_the_others(docs, store):
    (docs / "broken.pdf").write_bytes(b"not a pdf")
    summary = ingest(docs, store)
    assert summary["failed"] == ["broken.pdf"]
    assert summary["indexed"] == 2
