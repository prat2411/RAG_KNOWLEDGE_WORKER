"""RAG logic for Q&A with Groq and local JSON store."""

import json
import logging
import math
import re
from difflib import get_close_matches

from groq import Groq

from shared.config import GROQ_API_KEY, GROQ_MODEL, STORE_PATH, TOP_K


STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "how", "i", "in", "is", "it", "of", "on", "or", "that", "the", "to", "was",
    "were", "what", "when", "where", "who", "why", "with", "you", "your", "me", "my",
}


def normalize_token(token: str) -> str:
    t = token.lower()
    if len(t) <= 2:
        return ""

    if t in {"founder", "founders", "founded", "founding"}:
        t = "found"

    if t.endswith("ies") and len(t) > 4:
        t = t[:-3] + "y"
    elif t.endswith("ing") and len(t) > 5:
        t = t[:-3]
    elif t.endswith("ed") and len(t) > 4:
        t = t[:-2]
    elif t.endswith("s") and len(t) > 3:
        t = t[:-1]

    if t in STOPWORDS:
        return ""
    return t


def tokenize(text: str) -> set[str]:
    tokens = set()
    for raw in re.findall(r"[a-z0-9]+", text.lower()):
        norm = normalize_token(raw)
        if norm:
            tokens.add(norm)
    return tokens


def build_document_frequency(chunks: list[dict]) -> dict[str, int]:
    df = {}
    for chunk in chunks:
        seen = tokenize(chunk["text"])
        for tok in seen:
            df[tok] = df.get(tok, 0) + 1
    return df


def idf(token: str, df: dict[str, int], total_docs: int) -> float:
    return math.log((total_docs + 1) / (df.get(token, 0) + 1)) + 1.0


def score_chunk(query_tokens: set[str], doc_tokens: set[str], df: dict[str, int], total_docs: int) -> float:
    if not query_tokens or not doc_tokens:
        return 0.0

    score = 0.0
    for q in query_tokens:
        w = idf(q, df, total_docs)
        if q in doc_tokens:
            score += w
            continue

        candidates = [d for d in doc_tokens if d and d[0] == q[0] and abs(len(d) - len(q)) <= 2]
        close = get_close_matches(q, candidates, n=1, cutoff=0.75)
        if close:
            score += 0.7 * w

    return score / math.sqrt(len(query_tokens) * (len(doc_tokens) + 1))


def add_query_aware_boosts(question: str, source: str, base_score: float) -> float:
    q_tokens = tokenize(question)
    s = source.lower()
    boosted = base_score

    asks_founder = "found" in q_tokens
    asks_company = "insurellm" in q_tokens

    if asks_founder and "company" in s:
        boosted += 0.08
    if asks_founder and (s.endswith("about.md") or s.endswith("overview.md")):
        boosted += 0.12
    if asks_company and "company" in s:
        boosted += 0.05

    return boosted


def load_chunks() -> list[dict]:
    if not STORE_PATH.exists():
        return []
    data = json.loads(STORE_PATH.read_text(encoding="utf-8"))
    return data.get("chunks", [])


def retrieve(question: str, chunks: list[dict], top_k: int, df: dict[str, int]) -> list[dict]:
    q_tokens = tokenize(question)
    if not q_tokens:
        return []

    total_docs = len(chunks)
    scored = []
    for c in chunks:
        doc_tokens = tokenize(c["text"])
        base_score = score_chunk(q_tokens, doc_tokens, df, total_docs)
        score = add_query_aware_boosts(question, c["source"], base_score)
        if score > 0.02:
            scored.append({"score": score, **c})
    scored.sort(key=lambda x: x["score"], reverse=True)

    unique = []
    seen_sources = set()
    for item in scored:
        src = item["source"]
        if src in seen_sources:
            continue
        seen_sources.add(src)
        unique.append(item)
        if len(unique) >= top_k:
            break
    return unique


def is_greeting(text: str) -> bool:
    cleaned = text.strip().lower()
    letters_only = "".join(ch for ch in cleaned if ch.isalpha())
    if not letters_only:
        return False

    if letters_only in {"hi", "hey", "hello", "yo", "hiya"}:
        return True

    return bool(re.fullmatch(r"h+i+|he+y+|hello+|yo+", letters_only))


def ask_groq(client: Groq, question: str, contexts: list[dict]) -> str:
    context_text = "\n\n".join(
        [f"Source: {c['source']}\n{c['text'][:900]}" for c in contexts]
    )

    messages = [
        {
            "role": "system",
            "content": "Answer only from the supplied context. Do not mention file paths or source names. Give a direct answer in plain language. If context is missing, say you do not know.",
        },
        {
            "role": "user",
            "content": f"Context:\n{context_text}\n\nQuestion: {question}",
        },
    ]

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=messages,
        temperature=0.2,
    )
    return response.choices[0].message.content or "No response."


def build_local_answer(question: str, contexts: list[dict]) -> str:
    if not contexts:
        return "I could not find relevant context."

    candidates: list[str] = []
    seen: set[str] = set()

    for item in contexts[:4]:
        text = re.sub(r"\s+", " ", item["text"]).strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text):
            cleaned = sentence.strip()
            if len(cleaned) < 25:
                continue
            if any(token in cleaned.lower() for token in ["name]", "title", "date:", "d:\\", "source:"]):
                continue
            lowered = cleaned.lower()
            if any(keyword in lowered for keyword in ["insurellm", "equal opportunity employer", "diversity", "growth", "development", "commitment", "company", "family", "culture", "employee"]):
                key = lowered
                if key not in seen:
                    seen.add(key)
                    candidates.append(cleaned)

    if not candidates:
        summary = " ".join(
            " ".join(re.sub(r"\s+", " ", item["text"]).split()) for item in contexts[:3]
        )
        return summary[:500].strip() if summary else "I could not find relevant context."

    answer = " ".join(candidates[:2])
    answer = re.sub(r"\s+", " ", answer).strip()
    if len(answer) > 500:
        answer = answer[:497].rstrip() + "..."

    return answer


class RAGAnswerer:
    def __init__(self, client: Groq | None = None):
        self.chunks = load_chunks()
        self.df = build_document_frequency(self.chunks) if self.chunks else {}
        self.client = client if client is not None else (Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None)

    def answer_question(self, question: str) -> dict:
        cleaned_question = (question or "").strip()
        if not cleaned_question:
            return {"answer": "Please enter a question.", "context_docs": 0, "sources": []}

        if is_greeting(cleaned_question):
            return {
                "answer": "Hey! Ask me anything about Insurellm, contracts, products, or employees.",
                "context_docs": 0,
                "sources": [],
            }

        if not self.chunks:
            return {
                "answer": "No local store found. Ensure rag_store.json is committed or run ingest first.",
                "context_docs": 0,
                "sources": [],
            }

        top = retrieve(cleaned_question, self.chunks, TOP_K, self.df)
        if not top:
            return {"answer": "I could not find relevant context.", "context_docs": 0, "sources": []}

        if self.client is not None:
            try:
                answer = ask_groq(self.client, cleaned_question, top)
            except Exception as exc:
                # Log it: a hidden error here is how a retired model went unnoticed.
                logging.warning("Groq call failed, using local fallback: %s", exc)
                answer = build_local_answer(cleaned_question, top)
        else:
            answer = build_local_answer(cleaned_question, top)

        return {
            "answer": answer,
            "context_docs": len(top),
            "sources": [item["source"] for item in top],
        }
