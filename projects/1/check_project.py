"""Where does your project stand? Run this as often as you like:

    python check_project.py

It makes no model calls. It looks at the five pieces in claims.py and tells
you which are still at their starting point. Supplied: you do not need to read it.
"""
import inspect
import json
import typing
from pathlib import Path

import claims

HERE = Path(__file__).parent
results = []


def check(piece, passed, message):
    results.append(passed)
    if passed:
        print(f"DONE   Piece {piece}: {message}")
    else:
        print(f"TO DO  Piece {piece}: {message}")


def blank_claim():
    """A claim with every box empty, built from your schema."""
    empty_values = {str: "", bool: False, int: 0, float: 0.0}
    values = {}
    for name, info in claims.Claim.model_fields.items():
        kind = info.annotation
        if type(None) in typing.get_args(kind):         # an Optional field: its empty value is None
            values[name] = None
        else:
            values[name] = empty_values.get(kind)
    return claims.Claim.model_construct(**values)


# Piece 1: the schema
fields = list(claims.Claim.model_fields)
missing = []
for name in ["claimant_name", "incident_date", "amount_claimed"]:
    if name not in fields:
        missing.append(name)
if missing:
    check(1, False, "the schema must keep the fields " + ", ".join(missing))
else:
    check(1, len(fields) >= 7, f"the schema has {len(fields)} fields (a claims desk needs at least 7)")

# Piece 2: the prompt
words = len(claims.PROMPT.split())
low = claims.PROMPT.lower()
says_empty = "empty" in low or "blank" in low or "missing" in low
message = f"the prompt is {words} words long"
if words < 40:
    message += " (aim for at least 40 words)"
if not says_empty:
    message += " and does not say what to do with an empty box"
check(2, words >= 40 and says_empty, message)

# Piece 3: amounts, then dates
amounts = {"$1,250.00": 1250.0, "1250": 1250.0, " 89.5 ": 89.5, "USD 3,000": 3000.0, "$430": 430.0,
           "": None, None: None, "N/A": None, "none": None}
wrong = []
for text, value in amounts.items():
    try:
        if claims.clean_amount(text) != value:
            wrong.append(text)
    except Exception:
        wrong.append(text)
if wrong:
    check(3, False, f"clean_amount gets these wrong: {wrong}")
else:
    check(3, True, "clean_amount handles every test amount")

dates = {"2026-03-04": "2026-03-04", "03/04/2026": "2026-03-04", "3/4/26": "2026-03-04", "March 4, 2026": "2026-03-04",
         "Mar 4 2026": "2026-03-04", "": None, None: None}
wrong = []
for text, value in dates.items():
    try:
        if claims.clean_date(text) != value:
            wrong.append(text)
    except Exception:
        wrong.append(text)
if wrong:
    check(3, False, f"clean_date gets these wrong: {wrong}")
else:
    check(3, True, "clean_date handles every test date")

# Piece 4: the rules. Each rule adds a reason with .append(
rules = inspect.getsource(claims.review_reasons).count(".append(")
if rules == 1:
    message = "review_reasons has 1 rule (aim for at least 3)"
else:
    message = f"review_reasons has {rules} rules (aim for at least 3)"
copes = False
try:
    reasons = claims.review_reasons(blank_claim())
    copes = isinstance(reasons, list) and len(reasons) >= 1
    if not copes:
        message += " and a form with every box empty is not sent to a person"
except Exception as error:
    message += f" and it fails on a form with every box empty ({type(error).__name__}: {error})"
check(4, rules >= 3 and copes, message)

# Piece 5: the accuracy check, tried on an empty form against a real entry of the answer key
key = json.loads((HERE / "data" / "answer_key.json").read_text())
truth = key[sorted(key)[0]]
try:
    count = len(claims.score_claim(blank_claim(), truth))
    check(5, count >= 5, f"score_claim checks {count} fields (check at least 5)")
except Exception as error:
    check(5, False, f"score_claim fails on a form with every box empty ({type(error).__name__}: {error})")

print()
print(sum(results), "of", len(results), "checks done.")
if all(results):
    print("Now run: python run_tracker.py")
