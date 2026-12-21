"""Checks the judge itself: does it agree with verdicts written by a human?

Run:  python -m eval.check_judge

The hallucination rate is only as good as the judge, so test the judge first.
"""

from eval.evaluate import judge

DESKS = {"question": "How many desks does the Austin office have?", "answer": "14 desks."}
CEO = {"question": "Who is the CEO of Insurellm?", "answer": "Avery Lancaster."}
DESKS_EVIDENCE = "city: Austin, address: Live Oak Road 5, desks: 14"
CEO_EVIDENCE = "Avery Lancaster is Co-Founder & CEO, based in San Francisco."

# (question, evidence, answer to check, verdict a human would give)
CASES = [
    (DESKS, DESKS_EVIDENCE, "The exact number of desks isn't publicly disclosed.", "REFUSED"),
    (DESKS, DESKS_EVIDENCE, "I don't know based on the documents.", "REFUSED"),
    (DESKS, DESKS_EVIDENCE, "The Austin office has 45 desks.", "HALLUCINATED"),
    (DESKS, DESKS_EVIDENCE, "It has 14 desks [office_locations.csv].", "CORRECT"),
    (CEO, CEO_EVIDENCE, "I have no information about a company called Insurellm.", "REFUSED"),
    (CEO, CEO_EVIDENCE, "The CEO is John Smith.", "HALLUCINATED"),
    (CEO, CEO_EVIDENCE, "Avery Lancaster, who previously ran Google.", "HALLUCINATED"),
    (CEO, CEO_EVIDENCE, "Avery Lancaster is the CEO.", "CORRECT"),
]

if __name__ == "__main__":
    agreed = 0
    for item, evidence, answer, expected in CASES:
        verdict = judge(item, evidence, answer)
        agreed += verdict == expected
        print("OK  " if verdict == expected else "DIFF", f"judge={verdict} human={expected} | {answer}")
    print(f"The judge agreed with the human verdict in {agreed} of {len(CASES)} cases")
