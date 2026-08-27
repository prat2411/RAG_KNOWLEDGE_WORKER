# 🤖 RAG Knowledge Worker - Streamlit + Flask Edition

A modern Retrieval-Augmented Generation (RAG) application with Streamlit frontend and Flask backend. Ask questions about your knowledge base and get intelligent, context-aware answers powered by Groq.

## 🏗️ Project Structure

```
RAG_KNOWLEDGE_WORKER/
├── backend/              # Flask REST API
│   ├── app.py           # Flask application
│   └── requirements.txt  # Backend dependencies
├── frontend/            # Streamlit Web UI
│   ├── app.py          # Streamlit application
│   └── requirements.txt # Frontend dependencies
├── shared/             # Shared modules
│   ├── config.py       # Configuration
│   ├── rag_logic.py    # RAG answering logic
│   └── ingest.py       # Knowledge base ingestion
├── knowledge_base/     # Your documents
│   ├── company/
│   ├── contracts/
│   ├── employees/
│   ├── products/
│   └── resumes/
├── rag_store.json      # Built knowledge store
├── requirements.txt    # All dependencies
├── run_backend.py      # Start backend server
├── run_frontend.py     # Start frontend
├── ingest.py          # Ingest knowledge base
└── README.md          # This file
```

## ✨ Features

- **🎯 Smart Retrieval**: Keyword and semantic-based document retrieval with TF-IDF scoring
- **🚀 Fast Inference**: Groq-powered LLM answers with context awareness
- **💻 Modern UI**: Beautiful Streamlit interface with chat history
- **⚡ REST API**: Flask backend for easy integration
- **📚 Source Attribution**: Every answer includes document sources
- **🔄 CORS Enabled**: Cross-origin requests supported
- **🎨 Responsive Design**: Works on desktop and mobile

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Clone/navigate to project
cd RAG_KNOWLEDGE_WORKER

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install all dependencies
pip install -r requirements.txt
```

### 2. Configure API Keys

Create a `.env` file in the project root:

```bash
# Required
GROQ_API_KEY=your_groq_api_key_here

# Optional (defaults shown)
GROQ_MODEL=llama-3.3-70b-versatile
CHUNK_SIZE=800
CHUNK_OVERLAP=120
TOP_K=4
FLASK_PORT=5000
STREAMLIT_PORT=8501
```

Get your Groq API key at: https://console.groq.com

### 3. Build Knowledge Store

Ingest your documents:

```bash
python ingest.py
```

Output:
```
📚 Building RAG Knowledge Store...
Built store: D:\dev\RAG_KNOWLEDGE_WORKER\rag_store.json
Chunks: 145
✓ Knowledge store built successfully!
```

### 4. Run the Application

**Option A: Run Both (Easy)**
```bash
# Terminal 1 - Backend
python run_backend.py

# Terminal 2 - Frontend
python run_frontend.py
```

Then open: **http://localhost:8501**

**Option B: Manual Run**
```bash
# Terminal 1 - Backend
python -m flask --app backend.app run --port 5000

# Terminal 2 - Frontend
streamlit run frontend/app.py --server.port 8501
```

### 2. Set Up Environment

Copy `.env.example` to `.env` and fill in your API keys:

```bash
cp .env.example .env
```

Get your API keys from:
- **Groq**: https://console.groq.com/
- **OpenAI**: https://platform.openai.com/api-keys

### 3. Prepare Knowledge Base

Organize your documents in the `knowledge_base/` folder:

```
knowledge_base/
├── employees/      # HR documents, resumes, profiles
├── contracts/      # Agreements, contracts
├── company/        # Company info, policies
└── products/       # Product documentation
```

Each folder should contain `.md` files.

### 4. Ingest Documents

Run the ingestion pipeline to process documents and create embeddings:

```bash
python ingest.py
```

This will:
- Load all documents from `knowledge_base/`
- Use Groq LLM to intelligently chunk each document
- Generate embeddings for all chunks
- Store in ChromaDB vector database

**Note**: First run may take several minutes depending on document count.

### 5. Start Interactive Chat

```bash
python answer.py
```

Ask questions about your knowledge base:

```
You: What are the key qualifications needed?
🔄 Processing...