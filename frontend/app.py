"""Streamlit frontend for RAG Knowledge Worker."""

import streamlit as st
import json
from datetime import datetime
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from shared.rag_logic import RAGAnswerer

# Page configuration
st.set_page_config(
    page_title="RAG Knowledge Worker",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        max-width: 1200px;
    }
    .stTabs [data-baseweb="tab-list"] button {
        font-size: 16px;
        font-weight: 500;
    }
    .message-box {
        padding: 15px;
        border-radius: 8px;
        margin: 10px 0;
    }
    .answer-box {
        background-color: #f0f8ff;
        border-left: 4px solid #1f77b4;
    }
    .source-box {
        background-color: #f5f5f5;
        border-left: 4px solid #666;
    }
    .error-box {
        background-color: #ffe6e6;
        border-left: 4px solid #ff4444;
    }
    .success-box {
        background-color: #e6ffe6;
        border-left: 4px solid #44ff44;
    }
</style>
""", unsafe_allow_html=True)

# Initialize RAG Answerer
@st.cache_resource
def load_answerer():
    """Load RAG answerer once and cache it."""
    return RAGAnswerer()

# Initialize session state
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "answerer" not in st.session_state:
    st.session_state.answerer = load_answerer()

answerer = st.session_state.answerer


def ask_rag(question: str) -> dict:
    """Ask RAG answerer directly."""
    try:
        result = answerer.answer_question(question)
        return {
            "success": True,
            "answer": result["answer"],
            "sources": result["sources"],
            "context_docs": result["context_docs"]
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Error: {str(e)}"
        }


def get_kb_stats():
    """Get knowledge base statistics."""
    try:
        return {
            "total_chunks": len(answerer.chunks),
            "unique_sources": len(set(c.get("source", "") for c in answerer.chunks))
        }
    except:
        return {}


def get_sources_list():
    """Get list of available sources."""
    try:
        sources = set()
        for chunk in answerer.chunks:
            sources.add(chunk.get("source", "Unknown"))
        return sorted(list(sources))
    except:
        return []


# Header
col1, col2 = st.columns([3, 1])
with col1:
    st.title("🤖 RAG Knowledge Worker")
    st.markdown("Ask questions about your knowledge base using Retrieval-Augmented Generation (RAG)")
with col2:
    st.success("✓ System Ready")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings & Info")
    
    # Statistics
    if st.button("🔄 Refresh Stats", use_container_width=True):
        st.rerun()
    
    stats = get_kb_stats()
    if stats:
        st.metric("📚 Total Chunks", stats.get("total_chunks", "N/A"))
        st.metric("📄 Sources", stats.get("unique_sources", "N/A"))
    
    st.divider()
    
    # Knowledge base info
    st.subheader("📖 Available Sources")
    sources = get_sources_list()
    if sources:
        with st.expander(f"View {len(sources)} sources"):
            for i, source in enumerate(sources, 1):
                st.caption(f"{i}. {source}")
    else:
        st.info("No sources available yet.")
    
    st.divider()
    
    # Sidebar options
    st.subheader("🎯 Options")
    
    clear_history = st.button("🗑️ Clear Chat History", use_container_width=True)
    if clear_history:
        st.session_state.chat_history = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("""
    **💡 Tips:**
    - Ask specific questions about contracts, employees, and products
    - The system retrieves relevant documents and generates answers
    - Sources are shown with each answer
    - Greetings are recognized and responded to naturally
    """)


# Main chat area
tab1, tab2 = st.tabs(["💬 Chat", "📋 History"])

with tab1:
    # Chat display
    st.subheader("Conversation")
    
    if not st.session_state.chat_history:
        st.info("👋 Start a conversation! Type your question below.")
    
    # Display chat history
    for i, message in enumerate(st.session_state.chat_history):
        if message["role"] == "user":
            with st.chat_message("user", avatar="👤"):
                st.markdown(message["content"])
        else:
            with st.chat_message("assistant", avatar="🤖"):
                st.markdown(f"**Answer:**\n{message['content']}")
                if message.get("sources"):
                    with st.expander("📚 Sources"):
                        for source in message["sources"]:
                            st.caption(f"• {source}")
                if message.get("context_docs"):
                    st.caption(f"_Used {message['context_docs']} document(s)_")
    
    st.divider()
    
    # Input area
    st.subheader("Ask a Question")
    col1, col2 = st.columns([0.85, 0.15])
    
    with col1:
        question = st.text_input(
            "Your question:",
            placeholder="E.g., 'What products do you offer?' or 'Tell me about company culture'",
            label_visibility="collapsed"
        )
    
    with col2:
        submit = st.button("🔍 Ask", use_container_width=True)
    
    # Process question
    if submit and question:
        # Add user message to history
        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })
        
        # Show loading state
        with st.spinner("🔄 Searching knowledge base..."):
            result = ask_rag(question)
        
        if result["success"]:
            # Add assistant message to history
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": result["answer"],
                "sources": result.get("sources", []),
                "context_docs": result.get("context_docs", 0)
            })
            st.rerun()
        else:
            st.error(f"❌ Error: {result['error']}")


with tab2:
    st.subheader("Chat History")
    
    if not st.session_state.chat_history:
        st.info("No chat history yet. Start a conversation in the Chat tab!")
    else:
        # Display history with statistics
        st.info(f"📊 Total messages: {len(st.session_state.chat_history)}")
        
        for i, message in enumerate(st.session_state.chat_history, 1):
            if message["role"] == "user":
                st.write(f"**Q{(i+1)//2}:**", message["content"][:100] + "..." if len(message["content"]) > 100 else message["content"])
            else:
                st.write(f"**A{(i)//2}:**", message["content"][:150] + "..." if len(message["content"]) > 150 else message["content"])
            st.divider()
        
        # Export history
        if st.button("📥 Export as JSON", use_container_width=True):
            history_json = json.dumps(st.session_state.chat_history, indent=2)
            st.download_button(
                label="Download Chat History",
                data=history_json,
                file_name=f"chat_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )


# Footer
st.divider()
st.markdown("""
<div style="text-align: center; color: #888; font-size: 12px; margin-top: 20px;">
    <p>RAG Knowledge Worker v1.0 | Powered by Streamlit + Groq</p>
    <p>Built with ❤️ using Retrieval-Augmented Generation</p>
</div>
""", unsafe_allow_html=True)
