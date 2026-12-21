"""Shows how the similarity cutoff (MIN_SCORE) was chosen.

Run:  python -m eval.tune_cutoff

Prints the best score for questions the documents can answer and for questions
they cannot. A good cutoff sits between the two groups.
These questions are different from eval/questions.json, so the evaluation stays fair.
"""

from shared.config import MIN_SCORE
from shared.vector_store import get_store

ON_TOPIC = [
    "What are Insurellm's core values?",
    "What does Alex Chen do?",
    "Which product handles claims processing?",
    "How can I apply for a job at Insurellm?",
    "What fraud detection does Carllm have?",
    "When does the Roadway Insurance contract end?",
    "Who works on DevOps?",
    "What is Insurellm's mission?",
    "How long is the TechDrive confidentiality period?",
    "What is the price of the Lifellm Starter tier?",
]
OFF_TOPIC = [
    "What is the capital of France?",
    "How do I bake sourdough bread?",
    "Who won the 2018 football World Cup?",
    "Explain photosynthesis",
    "What is the boiling point of water?",
    "Write a poem about the sea",
    "How far is the moon?",
    "Best way to train a puppy",
    "What is quantum entanglement?",
    "Who painted the Mona Lisa?",
]


def best_score(question: str) -> float:
    [(_, distance)] = get_store().similarity_search_with_score(question, k=1)
    return 1 - distance


if __name__ == "__main__":
    for name, questions in [("ON-TOPIC", ON_TOPIC), ("OFF-TOPIC", OFF_TOPIC)]:
        scores = {q: best_score(q) for q in questions}
        print(f"\n{name}: lowest {min(scores.values()):.3f}, highest {max(scores.values()):.3f}")
        for question, score in sorted(scores.items(), key=lambda item: item[1]):
            print(f"  {score:.3f}  {question}")
    print("\nCurrent MIN_SCORE:", MIN_SCORE)
