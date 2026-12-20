"""Quick checks for the RAG system.

Run:  python test_rag.py          (offline, no API key needed)
      python test_rag.py --live   (also asks Groq one real question)
"""

import sys
from types import SimpleNamespace

from shared.config import KNOWLEDGE_BASE_PATH
from shared.rag_logic import RAGAnswerer, ask_groq


class FakeGroq:
    """Stands in for Groq, so tests are free, fast and always give the same result."""

    def __init__(self):
        # Copies the shape of the real client: client.chat.completions.create(...)
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))
        self.last_messages = None

    def create(self, model, messages, temperature):
        self.last_messages = messages
        message = SimpleNamespace(content="fake answer")
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_index_paths_are_relative():
    # A path like D:\dev\... only exists on one laptop, so it breaks after deployment.
    chunks = RAGAnswerer(client=FakeGroq()).chunks
    assert chunks, "Index is empty. Run: python ingest.py"
    for chunk in chunks:
        assert "\\" not in chunk["source"] and ":" not in chunk["source"]
        assert (KNOWLEDGE_BASE_PATH / chunk["source"]).exists()


def test_question_finds_right_document_and_sends_it_to_llm():
    fake = FakeGroq()
    result = RAGAnswerer(client=fake).answer_question("Who founded Insurellm?")
    assert result["answer"] == "fake answer"
    assert "company/about.md" in result["sources"]
    # The LLM can only answer correctly if the retrieved text is in the prompt.
    assert "Avery Lancaster" in fake.last_messages[1]["content"]


def test_greeting_does_not_call_llm():
    fake = FakeGroq()
    result = RAGAnswerer(client=fake).answer_question("hello")
    assert result["sources"] == []
    assert fake.last_messages is None


def live_check():
    """Call Groq directly, so a wrong key or retired model fails loudly."""
    answerer = RAGAnswerer()
    assert answerer.client, "GROQ_API_KEY is missing from .env"
    context = [c for c in answerer.chunks if c["source"] == "company/about.md"]
    answer = ask_groq(answerer.client, "Who founded Insurellm?", context)
    print("Groq answered:", answer)
    assert "Lancaster" in answer


if __name__ == "__main__":
    tests = [
        test_index_paths_are_relative,
        test_question_finds_right_document_and_sends_it_to_llm,
        test_greeting_does_not_call_llm,
    ]
    if "--live" in sys.argv:
        tests.append(live_check)
    for test in tests:
        test()
        print("PASS", test.__name__)
