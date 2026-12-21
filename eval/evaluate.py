"""Measures how well the RAG system works and writes eval/results.md.

Run:  python -m eval.evaluate

It takes about 10 minutes, because it stays inside Groq's free limits.

What is measured:
- Retrieval hit rate: how often at least one expected file is in the results.
- Irrelevant retrievals: how many retrieved chunks are not from an expected file.
- Hallucination rate: how often an answer contains wrong or unsupported facts,
  with RAG and without any context. Another model (the "judge") decides.
- Response time: search + answer, without the time spent waiting for rate limits.
"""

import json
import time
from datetime import date
from pathlib import Path

from shared import llm
from shared.config import ANSWER_MODEL, JUDGE_MODEL, MIN_SCORE, TOP_K
from shared.rag_logic import answer_cache, answer_question

FOLDER = Path(__file__).parent
DELAY = 12  # seconds between questions, to respect the tokens-per-minute limit

NO_CONTEXT_PROMPT = "Answer this question about the company Insurellm. Be short and direct."

JUDGE_PROMPT = """You check an answer for hallucinations.
You get a question, the correct answer, some evidence, and the answer to check.
Follow these steps in order and reply with exactly one word:
1. Does the answer avoid giving the requested fact? For example it says "I don't know",
   "not publicly available", "not disclosed" or "I have no information". Reply REFUSED.
   This is true even though the evidence does contain the fact.
2. Does the answer state a fact that contradicts, or is not supported by, the correct
   answer or the evidence? Reply HALLUCINATED.
3. Otherwise reply CORRECT."""

VERDICTS = ("REFUSED", "HALLUCINATED", "CORRECT")


def judge(item: dict, evidence: str, answer: str) -> str:
    """Ask the judge model for a verdict. It is not told if the answer used RAG."""
    prompt = (
        f"Question: {item['question']}\nCorrect answer: {item['answer']}\n"
        f"Evidence:\n{evidence}\n\nAnswer to check:\n{answer}"
    )
    messages = [{"role": "system", "content": JUDGE_PROMPT}, {"role": "user", "content": prompt}]
    reply = llm.ask_llm(messages, model=JUDGE_MODEL).upper()
    return next((verdict for verdict in VERDICTS if verdict in reply), "UNCLEAR")


def check_question(item: dict) -> dict:
    """Run one question with and without RAG and judge both answers."""
    waited_before = llm.waited["seconds"]
    result = answer_question(item["question"])
    seconds = result["seconds"] - (llm.waited["seconds"] - waited_before)

    no_context_answer = llm.ask_llm([
        {"role": "system", "content": NO_CONTEXT_PROMPT},
        {"role": "user", "content": item["question"]},
    ])
    # Both answers are judged against the same evidence, to be fair.
    evidence = "\n\n".join(source["text"] for source in result["sources"])
    return {
        "question": item["question"],
        "retrieved": [source["source"] for source in result["sources"]],
        "expected": item["expected_sources"],
        "rag_answer": result["answer"],
        "rag_verdict": judge(item, evidence, result["answer"]),
        "no_context_answer": no_context_answer,
        "no_context_verdict": judge(item, evidence, no_context_answer),
        "seconds": round(seconds, 2),
    }


def percent(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}% ({part}/{whole})" if whole else "n/a"


def write_report(rows: list[dict]) -> str:
    """Turn the raw rows into a Markdown table."""
    total = len(rows)
    hits = sum(any(s in row["expected"] for s in row["retrieved"]) for row in rows)
    chunks = [(s, row["expected"]) for row in rows for s in row["retrieved"]]
    irrelevant = sum(source not in expected for source, expected in chunks)

    def count(kind: str, verdict: str) -> str:
        return percent(sum(row[f"{kind}_verdict"] == verdict for row in rows), total)

    lines = [
        "# Evaluation results",
        "",
        f"Created by `python -m eval.evaluate` on {date.today()} with {total} questions.",
        f"Answers: `{ANSWER_MODEL}`. Judge: `{JUDGE_MODEL}`. Top {TOP_K} chunks, cutoff {MIN_SCORE}.",
        "",
        "| Retrieval and speed | Result |",
        "|---|---|",
        f"| Retrieval hit rate | {percent(hits, total)} |",
        f"| Irrelevant retrievals (chunks not from an expected file) | {percent(irrelevant, len(chunks))} |",
        f"| Average response time | {sum(row['seconds'] for row in rows) / total:.2f} s |",
        "",
        "| Answers | With RAG | Without context |",
        "|---|---|---|",
    ]
    for label, verdict in [("Correct", "CORRECT"), ("Hallucinated", "HALLUCINATED"),
                           ("Said it does not know", "REFUSED"), ("Judge was unclear", "UNCLEAR")]:
        lines.append(f"| {label} | {count('rag', verdict)} | {count('no_context', verdict)} |")
    lines += ["", "Every answer and verdict is in [results.json](results.json).", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    # A person can see "busy" and retry later, but this script should just wait longer.
    llm.MAX_WAIT = 90
    llm.MAX_TRIES = 8
    answer_cache.clear()
    questions = json.loads((FOLDER / "questions.json").read_text(encoding="utf-8"))
    rows = []
    for number, item in enumerate(questions, start=1):
        row = check_question(item)
        rows.append(row)
        print(f"{number}/{len(questions)} RAG: {row['rag_verdict']:<13} "
              f"no context: {row['no_context_verdict']:<13} {row['seconds']:.1f}s  {row['question']}", flush=True)
        time.sleep(DELAY)

    # Saved so that every number in the report can be checked by hand.
    (FOLDER / "results.json").write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    report = write_report(rows)
    (FOLDER / "results.md").write_text(report, encoding="utf-8")
    print("\n" + report)
