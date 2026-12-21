# RAG Knowledge Worker: portfolio summary

A question-answering app over company documents. It finds the relevant text, answers only from that text with file citations, and says "I don't know" when the documents have no answer.

## What it shows

- **Retrieval:** documents are embedded with `bge-small-en-v1.5` (fastembed, on the CPU) and searched in ChromaDB with cosine similarity.
- **Fewer made-up answers:** a similarity cutoff stops unrelated questions before they reach the AI, and the prompt allows only facts from the documents.
- **Five file formats:** Markdown, text, PDF, Word and CSV, each split in a way that suits it.
- **Efficient indexing:** file hashes are compared, so only new and changed files are indexed again.
- **Real-world limits:** retry with backoff for Groq's rate limits, clear error messages and a small answer cache.
- **Measured quality:** a 30-question evaluation compares answers with and without RAG.
- **Good habits:** FastAPI with Pydantic, offline pytest tests, ruff, GitHub Actions and Docker.

## Results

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

## Tools

Python, LangChain, ChromaDB, fastembed, Groq (`gpt-oss-120b`, with `gpt-oss-20b` as the judge), FastAPI, Streamlit, pytest, GitHub Actions.

## Read more

- [README.md](README.md): architecture, setup and limitations
- [eval/results.md](eval/results.md): full evaluation results
- [INTERVIEW_NOTES.md](INTERVIEW_NOTES.md): the ideas explained simply
