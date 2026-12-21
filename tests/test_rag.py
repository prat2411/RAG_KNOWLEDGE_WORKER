import pytest

from shared import rag_logic
from shared.ingest import ingest
from shared.rag_logic import DONT_KNOW, answer_question, build_messages, clean_citations, retrieve


@pytest.fixture
def llm_calls(monkeypatch):
    """Replace Groq with a fake that records what it was asked."""
    calls = []

    def fake_ask_llm(messages, api_key=None):
        calls.append(messages)
        return "24 days【leave.md】"

    monkeypatch.setattr(rag_logic, "ask_llm", fake_ask_llm)
    return calls


def test_retrieve_finds_the_right_file_first(docs, store):
    ingest(docs, store)
    doc, score = retrieve("annual leave is how many days", store)[0]
    assert doc.metadata["file_name"] == "leave.md"
    assert score >= rag_logic.MIN_SCORE


def test_prompt_has_context_file_name_and_question(docs, store):
    ingest(docs, store)
    system, user = build_messages("my question", retrieve("annual leave is 24 days", store))
    assert "only" in system["content"]
    assert "[leave.md]" in user["content"]
    assert "24 days" in user["content"]
    assert "my question" in user["content"]


def test_unrelated_question_never_reaches_the_llm(docs, store, llm_calls):
    ingest(docs, store)
    result = answer_question("quantum entanglement explained", store=store)
    assert result["answer"] == DONT_KNOW
    assert result["sources"] == []
    assert llm_calls == []


def test_answer_has_clean_citation_and_sources(docs, store, llm_calls):
    ingest(docs, store)
    result = answer_question("annual leave is how many days", store=store)
    assert result["answer"] == "24 days [leave.md]"
    assert result["sources"][0]["source"] == "leave.md"


def test_section_name_is_removed_from_citation():
    assert clean_citations("$5 [Contract - A.md - Terms]. See [b.pdf].") == "$5 [Contract - A.md]. See [b.pdf]."


def test_repeated_question_uses_the_cache(docs, store, llm_calls):
    ingest(docs, store)
    answer_question("annual leave is how many days", store=store)
    answer_question("Annual leave is how many days ", store=store)
    assert len(llm_calls) == 1


def test_cache_is_not_used_after_the_document_changes(docs, store, llm_calls):
    ingest(docs, store)
    answer_question("annual leave is how many days", store=store)
    (docs / "leave.md").write_text("# Leave\nannual leave is 30 days", encoding="utf-8")
    ingest(docs, store)
    answer_question("annual leave is how many days", store=store)
    assert len(llm_calls) == 2
