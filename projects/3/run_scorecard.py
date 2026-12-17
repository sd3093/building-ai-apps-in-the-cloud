"""Score your assistant on your test questions.

    python run_scorecard.py

For every line of questions.csv it asks the assistant, applies your checks from
piece 5, and has a model mark the answers against the ones you expected. The
table is saved in outputs/scorecard.csv. Answers are cached, so a second run
only asks the model about what has changed.
"""
import re
from pathlib import Path

import pandas as pd

from bootcamp import ask

import assistant
import engine

HERE = Path(__file__).parent

MARKER = """You are marking answers from an assistant that answers questions about official documents.
For each numbered item, compare ANSWER with EXPECTED.
Reply with one line for each item: the number, a colon, then yes or no.
Say yes only if ANSWER gives the same facts as EXPECTED. Extra detail is fine. A missing or different fact is a no."""


def mark(rows):
    """Ask a model whether each answer matches the expected one. One request for all of them."""
    if not rows:
        return []
    items = "\n".join(f"{number}. QUESTION: {row['question']} | EXPECTED: {row['expected']} | ANSWER: {' '.join(row['answer'].split())}"
                      for number, row in enumerate(rows, start=1))
    marks = dict(re.findall(r"^(\d+)\s*:\s*(yes|no)", ask(items, instructions=MARKER, cache=True).text.lower(), re.M))
    return [marks.get(str(number)) == "yes" for number in range(1, len(rows) + 1)]


def share(values):
    checked = [value for value in values if value is not None]
    return f"{sum(checked)} of {len(checked)}" if checked else "not checked yet (piece 5)"


if __name__ == "__main__":
    questions = pd.read_csv(HERE / "questions.csv", dtype=str).fillna("").to_dict("records")
    if not questions:
        raise SystemExit("questions.csv has no questions yet. That file is piece 4.")
    rows = []
    for number, row in enumerate(questions, start=1):
        result = engine.answer(row["question"])
        checks = assistant.check_answer(row, result)                      # piece 5
        rows.append({"number": number, "can_answer": bool(row["quote"].strip()), "question": row["question"], "expected": row["expected"],
                     "answer": result["text"], "retrieved": checks.get("retrieved"), "cited_right": checks.get("cited_right"),
                     "declined": checks.get("declined"), "cost": result["cost"] or 0.0, "seconds": result["seconds"],
                     "blocked": bool(result.get("blocked")), "why": result.get("why", "")})
    can = [row for row in rows if row["can_answer"]]
    cannot = [row for row in rows if not row["can_answer"]]
    for row, correct in zip(can, mark(can)):
        row["correct"] = correct and not row["blocked"]

    table = pd.DataFrame(rows)
    (HERE / "outputs").mkdir(exist_ok=True)
    table.to_csv(HERE / "outputs" / "scorecard.csv", index=False)

    print(f"Questions the documents can answer: {len(can)}")
    print("  retrieved the answer   ", share([row["retrieved"] for row in can]))
    print("  answered correctly     ", share([row.get("correct") for row in can]))
    print("  cited the right source ", share([row["cited_right"] for row in can]))
    print("  declined by mistake    ", share([row["declined"] for row in can]))
    print(f"Questions they cannot answer: {len(cannot)}")
    print("  declined, as it should ", share([row["declined"] for row in cannot]))
    print()
    print(f"Cost of this run: ${sum(row['cost'] for row in rows):.4f}. Saved outputs/scorecard.csv")
    blocked = [row for row in rows if row["blocked"]]
    if blocked:
        print()
        print("Refused by Azure's content filter, and counted as wrong:")
        for row in blocked:
            print(f"  {row['number']}. {row['question']}")
            print(f"     {row['why']}")
        print("  The filter reads the question and its sources together. The README says why real documents set it off.")
    slipped = [row for row in cannot if row["declined"] is False and not row["blocked"]]
    if slipped:
        print()
        print("Answered, although the documents cannot answer:")
        for row in slipped:
            print(f"  {row['number']}. {row['question']}")
            print(f"     answer:   {' '.join(row['answer'].split())[:200]}")
    wrong = [row for row in can if row.get("correct") is False and not row["blocked"]]
    if wrong:
        print()
        print("Answers marked wrong:")
        for row in wrong:
            print(f"  {row['number']}. {row['question']}")
            print(f"     expected: {row['expected']}")
            print(f"     answer:   {' '.join(row['answer'].split())[:200]}")
