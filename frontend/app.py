"""Streamlit chat UI.  Run:  streamlit run frontend/app.py"""

import sys
from pathlib import Path

import streamlit as st

# Streamlit only looks for modules next to this file, so add the project root.
sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import DATA_DIR  # noqa: E402
from shared.ingest import ingest, reset_index  # noqa: E402
from shared.llm import LLMError  # noqa: E402
from shared.loaders import LOADERS  # noqa: E402
from shared.rag_logic import answer_question  # noqa: E402

UPLOAD_DIR = DATA_DIR / "uploads"

st.set_page_config(page_title="RAG Knowledge Worker", page_icon="📚")


@st.cache_resource(show_spinner="First start: building the search index (a minute or two)...")
def prepare_index() -> dict:
    """Runs once per app start. The index is not in git, so a new server must build it."""
    return ingest()


def save_uploads(files: list) -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    for file in files:
        # Path(...).name drops any folders, so a file cannot be written somewhere else.
        (UPLOAD_DIR / Path(file.name).name).write_bytes(file.getvalue())


def delete_uploads() -> None:
    for path in UPLOAD_DIR.glob("*"):
        path.unlink()


def show_message(message: dict) -> None:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        if message.get("sources"):
            with st.expander(f"Sources ({len(message['sources'])} chunks)"):
                for source in message["sources"]:
                    st.markdown(f"**{source['source']}** (similarity {source['score']:.2f})")
                    st.text(source["text"])
        if "seconds" in message:
            st.caption(f"Answered in {message['seconds']:.2f} s")


def show_sidebar() -> str:
    """Draw the sidebar and return the visitor's own Groq key (often empty)."""
    with st.sidebar:
        st.header("Documents")
        # clear_on_submit empties the box, so a file is not added again on every rerun.
        with st.form("upload", clear_on_submit=True):
            files = st.file_uploader(
                "Add files", type=[ext.strip(".") for ext in LOADERS], accept_multiple_files=True
            )
            st.caption("Everyone using this app shares one index. Do not upload private files.")
            if st.form_submit_button("Add to index") and files:
                save_uploads(files)
                with st.spinner("Indexing..."):
                    summary = ingest()
                st.success(f"Indexed {summary['indexed']} new file(s)")
                if summary["failed"]:
                    st.warning("No text found in: " + ", ".join(summary["failed"]))

        if st.button("Reset index", help="Deletes uploaded files and rebuilds from the sample documents"):
            delete_uploads()
            with st.spinner("Rebuilding (a minute or two)..."):
                reset_index()
            st.success("Index rebuilt")

        if st.button("Clear chat"):
            st.session_state.messages = []

        st.header("Groq key (optional)")
        # Kept in this browser session only. It is never saved or logged.
        return st.text_input("Paste your own Groq key", type="password")


st.title("📚 RAG Knowledge Worker")
st.caption("Ask about Insurellm, a fictional insurance company. Answers come only from its documents.")

prepare_index()
user_key = show_sidebar()

# Streamlit reruns this file on every click. session_state is what survives.
if "messages" not in st.session_state:
    st.session_state.messages = []

for old_message in st.session_state.messages:
    show_message(old_message)

if question := st.chat_input("For example: How many days of annual leave do employees get?"):
    user_message = {"role": "user", "text": question}
    show_message(user_message)
    st.session_state.messages.append(user_message)

    try:
        with st.spinner("Searching the documents..."):
            result = answer_question(question, api_key=user_key.strip() or None)
        reply = {
            "role": "assistant",
            "text": result["answer"],
            "sources": result["sources"],
            "seconds": result["seconds"],
        }
    except LLMError as error:
        reply = {"role": "assistant", "text": f"⚠️ {error}"}

    show_message(reply)
    st.session_state.messages.append(reply)
