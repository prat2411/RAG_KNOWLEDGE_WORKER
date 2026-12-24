from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from shared.ingest import ingest
from shared.llm import LLMError
from shared.rag_logic import answer_question

app = FastAPI(title="RAG Knowledge Worker")


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=1000)


class Source(BaseModel):
    source: str
    score: float
    text: str


class Answer(BaseModel):
    answer: str
    sources: list[Source]
    seconds: float


class IngestSummary(BaseModel):
    indexed: int
    skipped: int
    removed: int
    failed: list[str]


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/ingest")
def run_ingest() -> IngestSummary:
    """Index new or changed files from the data/ folder."""
    return IngestSummary(**ingest())


@app.post("/ask")
def ask(body: Question) -> Answer:
    try:
        return Answer(**answer_question(body.question))
    except LLMError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
