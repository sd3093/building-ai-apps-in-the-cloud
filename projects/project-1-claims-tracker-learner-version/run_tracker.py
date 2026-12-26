"""Read every form into the tracker, then print the accuracy report, how your rules did, and the follow-up list.

    python run_tracker.py          # all twenty forms in data/forms
    python run_tracker.py 3        # the first three forms only

Supplied: you do not need to change it. It calls the five pieces in claims.py, so it
improves as they do. Answers are cached: a form is only read again when your schema or
your prompt changes. It saves what it finds in the outputs folder: tracker.csv, accuracy.csv,
follow_up.csv, and results.json, which check_project.py reads.
"""
import hashlib
import json
import sys
from pathlib import Path

import pandas as pd

import claims
from bootcamp import missed

HERE = Path(__file__).parent
DATA = HERE / "data"
if not DATA.is_dir():                    # the instructor version keeps no data of its own: it reads the learner version's
    DATA = HERE.parent / HERE.name.replace("-instructor-version", "-learner-version") / "data"
FORMS = DATA / "forms"                   # to read forms of your own, put them in a folder and name it here


def urgent_first(row):
    """Where a row goes in the follow-up list: urgent claims before the others."""
    if row.get("urgency") == "urgent":
        return 0
    return 1


def tracker_row(path, claim):
    """One line of the tracker: the fields you extracted, the cleaned amount and date, and the follow-up decision."""
    reasons = claims.review_reasons(claim)                      # piece 4
    row = {"file": Path(path).name}
    row.update(claim.model_dump())                              # the claim's fields, as a dictionary (piece 1)
    row["amount"] = claims.clean_amount(claim.amount_claimed)   # piece 3
    row["date"] = claims.clean_date(claim.incident_date)
    if reasons:
        row["needs_a_person"] = "yes"
    else:
        row["needs_a_person"] = "no"
    row["why"] = "; ".join(reasons)
    return row


def main():
    # 1. Which forms?
    paths = sorted(list(FORMS.glob("*.jpg")) + list(FORMS.glob("*.jpeg")) + list(FORMS.glob("*.png")))
    if len(sys.argv) > 1:
        paths = paths[:int(sys.argv[1])]            # python run_tracker.py 3 reads the first three
    if not paths:
        print("No form images found in", FORMS)
        return

    # 2. Read each form and build the tracker
    rows = []
    read = {}                                       # file name -> the Claim read from that form
    for number, path in enumerate(paths, start=1):
        claim = claims.extract_claim(path)          # pieces 1 and 2
        read[path.name] = claim
        rows.append(tracker_row(path, claim))
        print("read", number, "of", len(paths), "|", path.name)

    (HERE / "outputs").mkdir(exist_ok=True)
    pd.DataFrame(rows).to_csv(HERE / "outputs" / "tracker.csv", index=False)

    flagged = []                                    # the forms your rules send to a person
    for row in rows:
        if row["needs_a_person"] == "yes":
            flagged.append(row["file"])
    print()
    print(len(rows), "claims in outputs/tracker.csv;", len(flagged), "need a person")

    # 3. The accuracy report: your piece 5 against the answer key
    key_file = FORMS / "answer_key.json"
    if not key_file.is_file():
        key_file = FORMS.parent / "answer_key.json"
    if not key_file.is_file():
        print("No answer_key.json found, so there is no accuracy report.")
        return
    key = json.loads(key_file.read_text())

    scores = []
    for name, claim in read.items():
        if name in key:
            checks = {"file": name}
            checks.update(claims.score_claim(claim, key[name]))
            scores.append(checks)
    if not scores:
        print("None of these forms is in the answer key, so there is no accuracy report.")
        return

    fields = []                                     # the fields your score_claim checks
    for name in scores[0]:
        if name != "file":
            fields.append(name)

    table = pd.DataFrame(scores)
    print()
    print("ACCURACY REPORT")
    for field in fields:
        print("  ", field, "|", f"{table[field].mean():.0%}")

    failures = 0
    for row in scores:
        wrong = missed(row, fields)                 # the fields that did not match the answer key
        row["all_correct"] = len(wrong) == 0
        if wrong:
            failures += 1
    print("   every field right |", f"{(len(scores) - failures) / len(scores):.0%}")
    print()
    print(failures, "forms with at least one wrong field")
    for row in scores:
        if not row["all_correct"]:
            print("  ", row["file"], "|", ", ".join(missed(row, fields)))
    pd.DataFrame(scores).to_csv(HERE / "outputs" / "accuracy.csv", index=False)

    # 4. Your follow-up rules, against the forms that have a known problem
    with_problem = 0
    caught = 0
    without_problem = 0
    also_sent = 0
    not_caught = []
    for name in read:
        if name not in key:
            continue
        known = key[name].get("known_problems")
        if known:
            with_problem += 1
            if name in flagged:
                caught += 1
            else:
                not_caught.append("missed " + name + " | " + ", ".join(known))
        else:
            without_problem += 1
            if name in flagged:
                also_sent += 1
    if with_problem:
        print()
        print("FOLLOW-UP RULES")
        print("  ", caught, "of", with_problem, "forms with a known problem were sent to a person")
        for line in not_caught:
            print("  ", line)
        print("  ", also_sent, "of", without_problem, "forms with no known problem were also sent to a person")

    # 5. The follow-up list for the claims desk: the claims that need a person, urgent ones first
    listed = []
    for row in rows:
        if row["needs_a_person"] == "yes":
            listed.append(row)
    listed.sort(key=urgent_first)
    print()
    print("FOLLOW-UP LIST")
    for row in listed:
        print("  ", row["file"], "|", row.get("urgency") or "no urgency yet", "|", row.get("category") or "no category yet", "|", row["why"])
        if row.get("summary"):
            print("      ", row["summary"])
    pd.DataFrame(listed).to_csv(HERE / "outputs" / "follow_up.csv", index=False)

    # 6. The numbers check_project.py reads
    right = {}                                      # field -> the number of forms on which it was right
    for field in fields:
        right[field] = int(table[field].sum())
    with_summary = 0
    longest = 0
    for row in rows:
        words = len(str(row.get("summary") or "").split())
        if words:
            with_summary += 1
        if words > longest:
            longest = words
    made_with = hashlib.md5((HERE / "claims.py").read_bytes()).hexdigest()     # so the checker can tell an old run from a new one
    results = {"made_with": made_with, "forms": len(rows), "scored": len(scores), "right": right,
               "problem_forms": with_problem, "caught": caught,
               "clean_forms": without_problem, "clean_sent": also_sent, "with_summary": with_summary,
               "longest_summary": longest}
    (HERE / "outputs" / "results.json").write_text(json.dumps(results, indent=1))


if __name__ == "__main__":          # run only when you start this file yourself, not when app.py imports it
    main()
