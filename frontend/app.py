import sys
import time
from collections import Counter
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).parent.parent))

from shared.config import DATA_DIR  # noqa: E402
from shared.ingest import ingest, reset_index  # noqa: E402
from shared.llm import LLMError  # noqa: E402
from shared.loaders import LOADERS, find_files  # noqa: E402
from shared.rag_logic import answer_question  # noqa: E402

UPLOAD_DIR = DATA_DIR / "uploads"

EXAMPLES = [
    ("🏖️", "HR policy", "How many days of annual leave do employees get?"),
    ("📄", "Contracts", "What does WellCare Insurance pay per month?"),
    ("💡", "Products", "What fraud detection does Carllm have?"),
    ("🚫", "Not in the documents", "How do I bake sourdough bread?"),
]

st.set_page_config(page_title="RAG Knowledge Worker", page_icon="📚")


@st.cache_resource(show_spinner="First start: building the search index (a minute or two)...")
def prepare_index() -> dict:
    return ingest()


def save_uploads(files: list) -> None:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    for file in files:
        (UPLOAD_DIR / Path(file.name).name).write_bytes(file.getvalue())


def delete_uploads() -> None:
    for path in UPLOAD_DIR.glob("*"):
        path.unlink()


def type_out(text: str):
    for word in text.split(" "):
        yield word + " "
        time.sleep(0.02)


def show_sources(sources: list[dict]) -> None:
    with st.expander(f"📎 {len(sources)} source passages"):
        for source in sources:
            with st.container(border=True):
                folder, _, name = source["source"].rpartition("/")
                st.markdown(f"**{name}**")
                st.progress(min(source["score"], 1.0), text=f"{source['score']:.0%} similar · {folder}")
                st.text(source["text"])


def show_message(message: dict, typing: bool = False) -> None:
    with st.chat_message(message["role"], avatar="🧑" if message["role"] == "user" else "📚"):
        text = message["text"].replace("$", "\\$")
        if typing:
            st.write_stream(type_out(text))
        else:
            st.markdown(text)
        if message.get("sources"):
            show_sources(message["sources"])
        if "seconds" in message:
            st.caption(f"⏱️ {message['seconds']:.2f} s")


def show_examples() -> str | None:
    clicked = None
    columns = st.columns(2)
    for number, (icon, topic, question) in enumerate(EXAMPLES):
        with columns[number % 2].container(border=True):
            st.markdown(f"{icon} **{topic}**")
            if st.button(question, key=f"example_{number}", width="stretch"):
                clicked = question
    return clicked


def show_document_counts() -> None:
    types = Counter(path.suffix[1:].upper() for path in find_files(DATA_DIR))
    st.metric("Documents", sum(types.values()))
    st.caption(" · ".join(f"{count} {name}" for name, count in types.most_common()))


def show_sidebar() -> str:
    with st.sidebar:
        if st.button("✨ New chat", type="primary", width="stretch"):
            st.session_state.messages = []
        counts = st.container()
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

        with counts:
            show_document_counts()

        return st.text_input("Your own Groq key (optional)", type="password")


st.title("📚 RAG Knowledge Worker")
st.caption("Ask about Insurellm, a fictional insurance company. Every answer comes from its documents, with sources.")

prepare_index()
user_key = show_sidebar()

if "messages" not in st.session_state:
    st.session_state.messages = []

for old_message in st.session_state.messages:
    show_message(old_message)

examples = st.empty()
clicked_question = None
if not st.session_state.messages:
    with examples.container():
        clicked_question = show_examples()

question = st.chat_input("Ask a question about the documents") or clicked_question
if question:
    examples.empty()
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

    show_message(reply, typing=True)
    st.session_state.messages.append(reply)
