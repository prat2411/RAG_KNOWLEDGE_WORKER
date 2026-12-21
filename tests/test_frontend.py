import pytest
from streamlit.testing.v1 import AppTest

from shared import ingest, rag_logic
from shared.config import PROJECT_ROOT


@pytest.fixture
def page(monkeypatch):
    """The UI with a fake index and a fake answer."""
    reply = {
        "answer": "Between $5 and $9 [a.md].",
        "sources": [{"source": "hr/a.md", "score": 0.8, "text": "some text"}],
        "seconds": 0.5,
    }
    monkeypatch.setattr(ingest, "ingest", lambda: {})
    monkeypatch.setattr(rag_logic, "answer_question", lambda question, api_key=None: reply)
    return AppTest.from_file(str(PROJECT_ROOT / "frontend" / "app.py"), default_timeout=30).run()


def test_clicking_an_example_asks_it(page):
    page.button(key="example_0").click().run()
    assert not page.exception
    assert [message["role"] for message in page.session_state.messages] == ["user", "assistant"]
    # Dollar signs must be escaped, or they are shown as a formula.
    assert any(r"\$5 and \$9" in block.value for block in page.markdown)


def test_new_chat_clears_messages(page):
    page.chat_input[0].set_value("hello").run()
    assert len(page.session_state.messages) == 2
    next(button for button in page.button if "New chat" in button.label).click().run()
    assert not page.exception
    assert page.session_state.messages == []
