import pytest

from shared.config import DATA_DIR
from shared.loaders import find_files, load_file

SAMPLES = DATA_DIR / "samples"


@pytest.mark.parametrize(
    "file_name, expected",
    [
        ("expense_policy.pdf", "$75 per person"),
        ("leave_policy.docx", "24 days"),
        ("office_locations.csv", "city: Austin"),
    ],
)
def test_sample_files_are_read(file_name, expected):
    assert expected in load_file(SAMPLES / file_name)


@pytest.mark.parametrize("name", ["a.txt", "a.md"])
def test_text_files_are_read(tmp_path, name):
    path = tmp_path / name
    path.write_text("héllo", encoding="utf-8")
    assert load_file(path) == "héllo"


def test_unsupported_file_is_rejected(tmp_path):
    with pytest.raises(ValueError):
        load_file(tmp_path / "photo.png")


def test_find_files_ignores_other_types(docs):
    (docs / "photo.png").write_bytes(b"x")
    assert [path.name for path in find_files(docs)] == ["leave.md", "pets.txt"]
