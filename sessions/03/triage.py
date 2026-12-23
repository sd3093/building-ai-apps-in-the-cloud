"""Triage customer complaints from a CSV file and report how well it went.

    python triage.py

Change LIMIT to triage more or fewer complaints. Answers are cached, so running it again costs nothing.
"""
import csv
import json
import os

from bootcamp import ask, batches

INPUT = "data/complaints_500.csv"
OUTPUT = "outputs/triage_results.csv"
LIMIT = 20                     # how many complaints to triage

CATEGORIES = ["delivery", "order_status", "product_fault", "returns_refunds", "other"]
URGENCIES = ["urgent", "normal"]

PROMPT = """You sort customer messages for a home-goods retailer. Some are in Spanish.
For each numbered message choose one category from: {categories}.
Choose one urgency: urgent (waiting makes the problem worse, or someone is at risk) or normal.
Reply with JSON only: a list with one object per message, like
[{{"id": 1, "category": "delivery", "urgency": "normal"}}]

MESSAGES:
{messages}"""


def triage_ten(rows):
    """Send up to ten complaints in one request. Returns the model's records and what the call cost."""
    messages = ""
    for number, row in enumerate(rows, start=1):
        messages += f"{number}. {row['text']}\n"
    answer = ask(PROMPT.format(categories=", ".join(CATEGORIES), messages=messages), cache=True)
    try:
        records = json.loads(answer.text)
    except json.JSONDecodeError:
        records = []           # not JSON at all: every complaint in this batch counts as failed
    if not isinstance(records, list):
        records = []           # JSON, but not the list we asked for
    return records, answer.cost


# 1. Read the complaints
with open(INPUT, encoding="utf-8") as file:
    complaints = list(csv.DictReader(file))[:LIMIT]

# 2. Triage them, ten per request
results = []
cost = 0.0
for rows in batches(complaints, 10):
    try:
        records, spent = triage_ten(rows)
    except RuntimeError as error:      # the request itself failed: note it and carry on
        print("A batch failed:", error)
        records, spent = [], 0.0
    cost += spent
    for number, row in enumerate(rows, start=1):
        found = {}
        for record in records:
            if record.get("id") == number:
                found = record
        usable = found.get("category") in CATEGORIES and found.get("urgency") in URGENCIES
        results.append({"id": row["id"], "category": row["category"], "urgency": row["urgency"],
                        "model_category": found.get("category", ""), "model_urgency": found.get("urgency", ""),
                        "status": "ok" if usable else "failed"})
    print(len(results), "of", len(complaints), "done")

# 3. Save every result
os.makedirs("outputs", exist_ok=True)
with open(OUTPUT, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=list(results[0]))
    writer.writeheader()
    writer.writerows(results)

# 4. Report
ok = [row for row in results if row["status"] == "ok"]
right_category = 0
right_urgency = 0
for row in ok:
    if row["model_category"] == row["category"]:
        right_category += 1
    if row["model_urgency"] == row["urgency"]:
        right_urgency += 1

print()
print("Complaints:       ", len(results))
print("Failed:           ", len(results) - len(ok))
if ok:
    print("Category accuracy:", f"{right_category / len(ok):.0%}")
    print("Urgency accuracy: ", f"{right_urgency / len(ok):.0%}")
print("Cost of this run: ", f"${cost:.4f}")
print("Results saved to  ", OUTPUT)
