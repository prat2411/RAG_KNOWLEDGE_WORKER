from types import SimpleNamespace

import httpx
import pytest
from groq import AuthenticationError, RateLimitError

from shared import llm


def error(kind, status, headers=None):
    response = httpx.Response(status, headers=headers, request=httpx.Request("POST", "http://test"))
    return kind("error", response=response, body=None)


@pytest.fixture
def groq(monkeypatch):
    """A fake Groq. Tests put replies or errors in `replies`; waits land in `sleeps`."""
    fake = SimpleNamespace(replies=[], sleeps=[])

    def create(**_):
        reply = fake.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=reply))])

    client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
    monkeypatch.setattr(llm, "Groq", lambda **_: client)
    monkeypatch.setattr(llm.time, "sleep", fake.sleeps.append)
    monkeypatch.setenv("GROQ_API_KEY", "test-key")
    return fake


def test_retries_after_rate_limit(groq):
    groq.replies = [error(RateLimitError, 429, {"retry-after": "3"}), error(RateLimitError, 429), "hello"]
    assert llm.ask_llm([]) == "hello"
    assert groq.sleeps == [3.0, 2]  # first what Groq asked for, then our own backoff


def test_gives_a_friendly_message_when_always_busy(groq):
    groq.replies = [error(RateLimitError, 429)] * llm.MAX_TRIES
    with pytest.raises(llm.LLMError, match="busy"):
        llm.ask_llm([])


def test_does_not_make_the_user_wait_for_minutes(groq):
    groq.replies = [error(RateLimitError, 429, {"retry-after": "600"})]
    with pytest.raises(llm.LLMError, match="busy"):
        llm.ask_llm([])
    assert groq.sleeps == []


def test_wrong_key_is_explained(groq):
    groq.replies = [error(AuthenticationError, 401)]
    with pytest.raises(llm.LLMError, match="API key"):
        llm.ask_llm([])


def test_missing_key_is_explained(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    with pytest.raises(llm.LLMError, match="No Groq API key"):
        llm.ask_llm([])
