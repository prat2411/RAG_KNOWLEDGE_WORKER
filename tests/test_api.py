from fastapi.testclient import TestClient

from backend import app as backend
from shared.llm import LLMError

client = TestClient(backend.app)


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_ask(monkeypatch):
    reply = {"answer": "24 days", "sources": [], "seconds": 0.1}
    monkeypatch.setattr(backend, "answer_question", lambda question: reply)
    assert client.post("/ask", json={"question": "How many days?"}).json() == reply


def test_empty_question_is_rejected():
    assert client.post("/ask", json={"question": ""}).status_code == 422


def test_busy_llm_returns_503(monkeypatch):
    def busy(question):
        raise LLMError("busy, try again")

    monkeypatch.setattr(backend, "answer_question", busy)
    response = client.post("/ask", json={"question": "hi"})
    assert response.status_code == 503
    assert response.json()["detail"] == "busy, try again"


def test_ingest(monkeypatch):
    summary = {"indexed": 1, "skipped": 0, "removed": 0, "failed": []}
    monkeypatch.setattr(backend, "ingest", lambda: summary)
    assert client.post("/ingest").json() == summary
