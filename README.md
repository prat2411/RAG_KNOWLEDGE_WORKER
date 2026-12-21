# RAG Knowledge Worker

![CI](https://github.com/prat2411/RAG_KNOWLEDGE_WORKER/actions/workflows/ci.yml/badge.svg)

A chat app that answers questions about a company's documents, shows which files each answer came from, and says "I don't know" when the documents don't contain the answer.

**Live demo:** _add your Streamlit link here after deploying (see [DEPLOYMENT.md](DEPLOYMENT.md))_

_Screenshot: to be added_
<!-- Save an image as docs/screenshot.png, then replace the line above with:
![Screenshot of the chat](docs/screenshot.png) -->

## The problem

Company knowledge is spread over contracts, HR files, policies and spreadsheets. Searching by keyword misses text that uses different words, and asking a chatbot directly gives answers that sound right but are made up, because it has never seen the documents.

RAG (Retrieval-Augmented Generation) fixes this: first find the relevant text, then let the AI answer using only that text.

The sample data describes Insurellm, a fictional insurance company: 76 Markdown files, 5 PDFs, 5 Word files and 3 CSVs.

## How it works

```mermaid
flowchart LR
    subgraph Indexing
        A[MD, TXT, PDF,<br>DOCX, CSV files] --> B{File hash<br>changed?}
        B -- no --> S[Skip]
        B -- yes --> C[Split into chunks]
        C --> D[Embed with<br>bge-small]
        D --> E[(ChromaDB)]
    end
    subgraph Answering
        Q[Question] --> F[Embed question]
        F --> G[Find top 5 chunks]
        E --> G
        G --> H{Similarity<br>at least 0.6?}
        H -- no --> I["I don't know"]
        H -- yes --> J[Groq LLM]
        J --> K[Answer with<br>file citations]
    end
```

## Tech stack

| Part | Tool | Why |
|---|---|---|
| Answers | Groq, `openai/gpt-oss-120b` | Free tier and fast |
| Embeddings | fastembed, `BAAI/bge-small-en-v1.5` | 65 MB, runs on a CPU, no PyTorch |
| Vector database | ChromaDB | Saves to a folder, needs no server |
| Splitting and glue | LangChain (core, text splitters, Chroma) | Only the small packages |
| API | FastAPI | Checks input and creates docs by itself |
| UI | Streamlit | A full chat UI in Python |
| Tests | pytest, ruff, GitHub Actions | Run on every push |

## Evaluation

Measured on 30 questions by [`eval/evaluate.py`](eval/evaluate.py). Full table: [eval/results.md](eval/results.md).

| Metric | With RAG | Without context |
|---|---|---|
| Correct answers | 96.7% (29/30) | 16.7% (5/30) |
| Hallucinated answers | 3.3% (1/30) | 40.0% (12/30) |
| Said it does not know | 0.0% (0/30) | 43.3% (13/30) |

| Metric | Result |
|---|---|
| Retrieval hit rate (an expected file was found) | 96.7% (29/30) |
| Irrelevant retrievals (chunks not from an expected file) | 35.4% (46/130) |
| Average response time | 1.21 s |

How to read this:

- The verdicts come from an AI judge. A manual check of all 60 found one clear mistake: a lucky correct guess without context was marked as a hallucination (question 28). Counting it as correct gives 36.7% (11/30) instead of 40.0%.
- The one RAG failure is on the same question: the search found a customer's contract with different service credits instead of the general support handbook.
- Response time was measured on a laptop, one question at a time, without rate-limit waiting.

## Setup

You need Python 3.11 or 3.12 and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/prat2411/RAG_KNOWLEDGE_WORKER.git
cd RAG_KNOWLEDGE_WORKER
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS or Linux
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and put your key in it. Then:

```bash
python ingest.py          # build the index (about a minute, and downloads the model once)
python run_frontend.py    # chat at http://localhost:8501
python run_backend.py     # API docs at http://localhost:8000/docs
```

Or with Docker: `docker compose up --build`

### API

| Endpoint | What it does |
|---|---|
| `GET /health` | Shows that the server is running |
| `POST /ingest` | Indexes new and changed files in `data/` |
| `POST /ask` | Body: `{"question": "..."}`. Returns the answer, sources and time |

### Tests and evaluation

```bash
pip install -r requirements-dev.txt
pytest                        # offline, takes seconds
ruff check .
python -m eval.evaluate       # measures quality, takes about 10 minutes
python -m eval.tune_cutoff    # shows how the 0.6 cutoff was chosen
python -m eval.check_judge    # compares the judge with human verdicts
```

## Project structure

```
data/          documents to search
shared/        the RAG code: loaders, chunking, embeddings, vector store, LLM, pipeline
backend/       FastAPI app
frontend/      Streamlit app
eval/          questions, evaluation scripts and results
tests/         pytest tests
scripts/       creates the sample PDF, DOCX and CSV files
```

## Limitations

- Each question is answered on its own. A follow-up like "and what does she earn?" does not work, because the chat history is shown but not sent to the search.
- Questions about all documents at once ("how many contracts are there in total?") are unreliable, because the AI sees only 5 chunks.
- Scanned PDFs are pictures without text, so they are skipped. Reading them would need OCR.
- Everyone who uses the deployed app shares one index, and there is no login.
- The evaluation is small (30 questions) and written by the project author, and an AI judge can make mistakes.
- Groq's free tier limits how many questions can be asked per minute.

## Future work

- Rewrite follow-up questions using the chat history
- Combine vector search with keyword search, and rerank the results
- Separate index per user, with login
- More evaluation questions, including ones the documents cannot answer
