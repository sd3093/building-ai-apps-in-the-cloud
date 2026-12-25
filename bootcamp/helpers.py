"""Small helpers the notebooks use, so each notebook can show its idea and not the bookkeeping around it.

    from bootcamp import column, contains, share_correct

Most are a few plain lines. You never need to read them, but you can: open this file when you are curious.
"""
import json
import re

COMMON_WORDS = set("""a an and or the of to in for with on at by from as is are be do does can how what when where which
who will i my me we you your it if this that these those not have has had was were but so than then there their our""".split())


# ---------------------------------------------------------------------------
# Lists of records
# ---------------------------------------------------------------------------

def batches(items, size=10):
    """Cut a list (or a table) into pieces of `size`, in order: one piece for each request."""
    if hasattr(items, "columns"):                   # a pandas table: each row becomes a dictionary
        items = items.to_dict("records")
    items = list(items)
    pieces = []
    for start in range(0, len(items), size):
        pieces.append(items[start:start + size])
    return pieces


def numbered(texts):
    """Texts as a numbered list, one on each line: "1. ...", "2. ...". The model refers to them by number."""
    lines = []
    for number, text in enumerate(texts, start=1):
        lines.append(f"{number}. {text}")
    return "\n".join(lines)


def column(records, name):
    """One field from every record, as a list: column(pages, "title") is every page's title, in order.

    A record can be a dictionary or an answer with fields. A missing record (None) gives an empty text.
    """
    values = []
    for record in records:
        if record is None:
            values.append("")
        elif isinstance(record, dict):
            values.append(record[name])
        else:
            values.append(getattr(record, name))
    return values


def read_records(path):
    """Read a .jsonl file, which holds one record on each line. Returns the records as a list of dictionaries."""
    records = []
    with open(path, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                records.append(json.loads(line))
    return records


def top(records, scores, k=3):
    """The k records with the highest scores, best first. Each comes back as a copy, with its score added."""
    ranked = []
    for position, score in enumerate(scores):
        ranked.append((-float(score), position))    # sorting puts the highest score first, and the earlier record first in a tie
    ranked.sort()
    best = []
    for negative_score, position in ranked[:k]:
        record = dict(records[position])
        record["score"] = -negative_score
        best.append(record)
    return best


# ---------------------------------------------------------------------------
# Text
# ---------------------------------------------------------------------------

def tidy(text):
    """Lower case, with every run of spaces and line breaks made one space."""
    return " ".join(str(text).lower().split())


def contains(text, quote):
    """True if the quote appears in the text, whatever its capitals and line breaks. An empty quote is never found."""
    if not quote:
        return False
    return tidy(quote) in tidy(text)


def key_words(text, shortest=3):
    """The distinct words of a text, in lower case, leaving out short words and common ones such as "the" and "with"."""
    found = set()
    for word in re.findall(r"[a-z0-9]+(?:-[a-z0-9]+)*", str(text).lower()):
        if len(word) >= shortest and word not in COMMON_WORDS:
            found.add(word)
    return found


def numbered_lines(reply):
    """The numbered lines of a reply, as {number: the rest of the line}.

    "3. delivery", "3: delivery" and "3) delivery" all give {3: "delivery"}. Lines without a number are left out.
    """
    found = {}
    for line in str(reply).splitlines():
        match = re.match(r"\W*(\d+)\W+(.*)", line)
        if match:
            found[int(match.group(1))] = match.group(2).strip()
    return found


def bracket_numbers(text):
    """The numbers a text gives in square brackets, such as [2], each once, smallest first."""
    numbers = []
    for found in re.findall(r"\[(\d+)\]", str(text)):
        if int(found) not in numbers:
            numbers.append(int(found))
    return sorted(numbers)


def read_date(text, month_first):
    """Read a date written in one of the common ways. Returns it as YYYY-MM-DD, or None when there is no date to read.

    "2026-03-04", "03/04/2026", "3/4/26", "March 4, 2026", "Mar 4 2026" and "4 March 2026" all work.
    For a date written with numbers only, you must say which comes first: month_first=True reads 03/04/2026
    as March 4 (United States), and month_first=False reads it as 3 April (most other countries).
    A two-digit year is never read as a year that has not come yet: 3/4/26 is 2026, and 4/27/59 is 1959.
    """
    from datetime import date, datetime
    if text is None:
        return None
    text = " ".join(str(text).replace(",", " ").split())        # no commas, and single spaces
    if month_first:
        with_numbers = ["%m/%d/%Y", "%m/%d/%y", "%m-%d-%Y", "%m-%d-%y", "%m.%d.%Y", "%m.%d.%y"]
    else:
        with_numbers = ["%d/%m/%Y", "%d/%m/%y", "%d-%m-%Y", "%d-%m-%y", "%d.%m.%Y", "%d.%m.%y"]
    with_names = ["%B %d %Y", "%b %d %Y", "%d %B %Y", "%d %b %Y"]
    for pattern in ["%Y-%m-%d"] + with_numbers + with_names:
        try:
            found = datetime.strptime(text, pattern).date()
        except ValueError:
            continue                                             # not written this way: try the next one
        if "%y" in pattern and found.year > date.today().year:   # a two-digit year, read as a year still to come
            found = found.replace(year=found.year - 100)         # so it is from the last century: 59 is 1959
        return found.isoformat()
    return None


def days_between(first, second):
    """The number of days from one date to a later one, both written as YYYY-MM-DD. None if either is missing or unreadable."""
    from datetime import date
    if not first or not second:
        return None
    try:
        return (date.fromisoformat(second) - date.fromisoformat(first)).days
    except ValueError:                  # one of them is not written as YYYY-MM-DD
        return None


# ---------------------------------------------------------------------------
# Checking answers against an answer key
# ---------------------------------------------------------------------------

def same_text(read, truth):
    """True when two texts match once capitals, spaces and punctuation are ignored: "LH-1042" and "lh 1042"."""
    return _letters_and_digits(read) == _letters_and_digits(truth)


def _letters_and_digits(text):
    kept = ""
    for character in str(text).lower():
        if character.isalnum():
            kept += character
    return kept


def same_number(read, truth):
    """True when two amounts match to the cent, or when both are missing."""
    if _missing(read) or _missing(truth):
        return _missing(read) and _missing(truth)
    return abs(float(read) - float(truth)) < 0.005


def _missing(value):
    return value is None or value == "" or value != value       # value != value is True only for "not a number"


def missed(row, fields):
    """The names of the fields that are not True in a row of checks: the ones that did not match the answer key."""
    names = []
    for field in fields:
        if not row[field]:
            names.append(field)
    return names


def share_correct(table, columns, by=None):
    """The share of rows where each column is True, from 0 to 1, as a small table.

    `by` names a column (or a list of columns) to split the rows into groups first.
    """
    import pandas as pd
    table = pd.DataFrame(table)
    if isinstance(columns, str):
        columns = [columns]
    checks = table[columns].astype(float)           # True counts as 1 and False as 0, so the mean is the share that is True
    if by is None:
        return checks.mean().round(2).to_frame("share correct")
    groups = [by] if isinstance(by, str) else list(by)
    for name in groups:
        checks[name] = table[name]
    return checks.groupby(groups).mean().round(2)


# ---------------------------------------------------------------------------
# One request for several texts
# ---------------------------------------------------------------------------

def ask_each(texts, instructions, schema, size=10, cache=True):
    """Ask the model the same thing about every text, `size` texts in each request, as Session 3 did by hand.

    Returns one record of `schema` for each text, in the same order. Where the model gave no answer for a
    text, its record is None.
    """
    from pydantic import create_model

    from . import ask

    numbered_schema = create_model("Numbered" + schema.__name__, __base__=schema, number=(int, ...))
    records = []
    for batch in batches(texts, size):
        answer = ask(f"{instructions}\n\nMESSAGES:\n{numbered(batch)}", schema=list[numbered_schema], cache=cache)
        by_number = {}
        for item in answer.data:
            by_number[item.number] = item
        for number in range(1, len(batch) + 1):
            item = by_number.get(number)
            if item is None:
                records.append(None)
            else:
                records.append(schema(**item.model_dump(exclude={"number"})))
    return records


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------

def bar_chart(values, title="", label="", percent=False, sideways=False):
    """Draw a bar for each name in `values`, which is a dictionary such as {"keyword": 0.78, "vector": 0.85}."""
    import matplotlib.pyplot as plt
    values = dict(values)
    names = list(values.keys())
    numbers = [float(number) for number in values.values()]
    plt.figure(figsize=(8, 0.45 * len(names) + 1.6 if sideways else 3.6))
    if sideways:
        names, numbers = names[::-1], numbers[::-1]         # the first name at the top
        bars = plt.barh(names, numbers, color="#14808F")
        plt.xlabel(label)
    else:
        bars = plt.bar(names, numbers, color="#14808F")
        plt.ylabel(label)
        plt.xticks(rotation=20)
    labels = [f"{number:.0%}" if percent else f"{number:g}" for number in numbers]
    plt.bar_label(bars, labels=labels, padding=3)
    if percent:
        (plt.xlim if sideways else plt.ylim)(0, 1.12)
    plt.title(title)
    plt.tight_layout()
    plt.show()


def meaning_map(vectors, labels, title=""):
    """Draw every vector as a dot, placed so that texts with similar meaning land near each other.

    `labels` gives a group name for each vector (for example its document). Each group gets its own color.
    The 512 numbers of each vector are squeezed into 2 for the picture, with a method called principal component analysis.
    """
    import matplotlib.pyplot as plt
    import numpy as np
    vectors = np.array(vectors)
    centered = vectors - vectors.mean(axis=0)
    directions = np.linalg.svd(centered, full_matrices=False)[2][:2]
    points = centered @ directions.T
    labels = list(labels)
    plt.figure(figsize=(9, 6))
    for group in sorted(set(labels)):
        mine = [index for index, label in enumerate(labels) if label == group]
        plt.scatter(points[mine, 0], points[mine, 1], s=22, label=group)
    plt.legend(fontsize=8)
    plt.title(title)
    plt.xticks([])
    plt.yticks([])
    plt.show()
