# Evaluation results

Created by `python -m eval.evaluate` on 2026-12-21 with 30 questions.
Answers: `openai/gpt-oss-120b`. Judge: `openai/gpt-oss-20b`. Top 5 chunks, cutoff 0.6.

| Retrieval and speed | Result |
|---|---|
| Retrieval hit rate | 96.7% (29/30) |
| Irrelevant retrievals (chunks not from an expected file) | 35.4% (46/130) |
| Average response time | 1.21 s |

| Answers | With RAG | Without context |
|---|---|---|
| Correct | 96.7% (29/30) | 16.7% (5/30) |
| Hallucinated | 3.3% (1/30) | 40.0% (12/30) |
| Said it does not know | 0.0% (0/30) | 43.3% (13/30) |
| Judge was unclear | 0.0% (0/30) | 0.0% (0/30) |

Every answer and verdict is in [results.json](results.json).
