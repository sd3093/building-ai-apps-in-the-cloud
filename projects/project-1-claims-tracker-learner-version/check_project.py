"""Where does your project stand? Run this as often as you like:

    python check_project.py

It makes no model calls. It looks at the five pieces in claims.py, at the numbers
your last tracker run saved, and at report.txt, and tells you what is still to do
in each of the five parts of the brief. Supplied: you do not need to read it.
"""
import hashlib
import inspect
import json
import typing
from pathlib import Path

import claims

HERE = Path(__file__).parent
DATA = HERE / "data"
if not DATA.is_dir():                    # the instructor version keeps no data of its own: it reads the learner version's
    DATA = HERE.parent / HERE.name.replace("-instructor-version", "-learner-version") / "data"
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


print("PART 1  A working tracker")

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
key = json.loads((DATA / "answer_key.json").read_text())
truth = key[sorted(key)[0]]
try:
    count = len(claims.score_claim(blank_claim(), truth))
    check(5, count >= 5, f"score_claim checks {count} fields (check at least 5)")
except Exception as error:
    check(5, False, f"score_claim fails on a form with every box empty ({type(error).__name__}: {error})")

first_part = list(results)                # the six checks of Part 1


# ---------------------------------------------------------------------------
# Parts 2 to 5 look at what your last full tracker run saved in outputs/results.json, and at report.txt.
# ---------------------------------------------------------------------------


def part(number, passed, message):
    results.append(passed)
    if passed:
        print(f"DONE   Part {number}: {message}")
    else:
        print(f"TO DO  Part {number}: {message}")


def report_sections():
    """What you wrote under each heading of report.txt: heading number -> your own lines."""
    written = {}
    current = None
    path = HERE / "report.txt"
    if not path.is_file():
        return written
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("== ") and line[3:4].isdigit():      # a heading, such as == 3. SERVICE OR MODEL ==
            current = int(line[3])
            written[current] = []
        elif current and line and not line.startswith(">"):     # lines that start with > are the instructions
            written[current].append(line)
    return written


def counted(count, word):
    """The count with its word, in the plural unless there is exactly one: 1 change, 3 changes."""
    if count == 1:
        return f"1 {word}"
    return f"{count} {word}s"


def words_in(lines):
    return len(" ".join(lines).split())


numbers = None
waiting = "needs a full tracker run"
how = "Run python run_tracker.py, with no number after it: these checks read the numbers a full run saves."
saved = HERE / "outputs" / "results.json"
if saved.is_file():
    numbers = json.loads(saved.read_text())
    if numbers.get("forms", 0) < 20 or numbers.get("scored", 0) < 20:
        numbers = None
    elif numbers.get("made_with") != hashlib.md5((HERE / "claims.py").read_bytes()).hexdigest():
        numbers = None
        how = "claims.py has changed since your last tracker run. Run python run_tracker.py again."
report = report_sections()

print()
print("PART 2  Good enough to trust")
if numbers is None:
    print("       " + how)
    part(2, False, f"all twenty forms in the tracker ({waiting})")
    part(2, False, f"seven fields scored, each right on at least 18 of the 20 forms ({waiting})")
    part(2, False, f"all eight problem forms sent to a person ({waiting})")
    part(2, False, f"no more than one clean form sent to a person ({waiting})")
else:
    part(2, True, "all twenty forms are in the tracker")
    read_fields = []                      # the fields read from the form: category and urgency belong to Part 3
    low = []
    for name, count in numbers["right"].items():
        if name not in ("category", "urgency"):
            read_fields.append(name)
            if count < 18:
                low.append(f"{name} {count} of 20")
    message = f"you score {len(read_fields)} fields read from the form (score at least 7)"
    if low:
        message += "; below 18 of 20: " + ", ".join(low)
    elif len(read_fields) >= 7:
        message += ", and each is right on at least 18 of the 20 forms"
    part(2, len(read_fields) >= 7 and not low, message)
    part(2, numbers["caught"] == numbers["problem_forms"],
         f"{numbers['caught']} of {numbers['problem_forms']} problem forms are sent to a person")
    part(2, numbers["clean_sent"] <= 1,
         f"{numbers['clean_sent']} of {numbers['clean_forms']} clean forms are sent to a person as well (no more than 1)")
changes = len(report.get(1, []))
part(2, changes >= 3, f"report.txt, heading 1, lists {counted(changes, 'change')} and what each did (at least 3)")
part(2, words_in(report.get(2, [])) >= 30, "report.txt, heading 2, says what the tracker still gets wrong (at least 30 words)")

print()
print("PART 3  Sort the claims and brief a colleague")
missing = []
for name in ["category", "urgency", "summary"]:
    if name not in fields:
        missing.append(name)
if missing:
    part(3, False, "the schema has no field called " + ", ".join(missing))
else:
    part(3, True, "the schema has category, urgency and summary")
if numbers is None:
    part(3, False, f"category and urgency each right on at least 18 of the 20 forms ({waiting})")
    part(3, False, f"a summary of 30 words or fewer for every claim ({waiting})")
else:
    right = numbers["right"]
    if "category" not in right or "urgency" not in right:
        part(3, False, "score_claim does not check category and urgency yet")
    else:
        part(3, right["category"] >= 18 and right["urgency"] >= 18,
             f"category is right on {right['category']} of 20 forms and urgency on {right['urgency']} (at least 18 each)")
    part(3, numbers["with_summary"] == numbers["forms"] and numbers["longest_summary"] <= 30,
         f"{numbers['with_summary']} of {numbers['forms']} claims have a summary; the longest is "
         f"{numbers['longest_summary']} words (every claim, 30 words or fewer)")

print()
print("PART 4  Service or model, and what it costs")
part(4, words_in(report.get(3, [])) >= 40, "report.txt, heading 3, compares the service with the model (at least 40 words)")
cost = " ".join(report.get(4, []))
has_figure = False
for position in range(len(cost) - 1):
    if cost[position] == "$" and cost[position + 1].isdigit():
        has_figure = True
part(4, has_figure and words_in(report.get(4, [])) >= 20,
     "report.txt, heading 4, gives the cost of 1,000 forms in dollars and how you worked it out (at least 20 words)")

print()
print("PART 5  Your own documents, and a demo")
part(5, words_in(report.get(5, [])) >= 40, "report.txt, heading 5, says what happened with your own documents (at least 40 words)")
steps = len(report.get(6, []))
part(5, steps >= 3, f"report.txt, heading 6, lists {counted(steps, 'thing')} you will show in your demo (at least 3)")

print()
print(sum(results), "of", len(results), "checks done.")
if all(results):
    print("Every part is done. Read your report once more, then show someone your tracker.")
elif all(first_part) and numbers is None:
    print("Part 1 is done. Now run: python run_tracker.py")
