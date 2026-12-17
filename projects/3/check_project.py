"""Where does your project stand? Run this as often as you like:

    python check_project.py

It makes no model calls and does not touch your index. It looks at your five
pieces and tells you which are still at their starting point.
"""
from pathlib import Path

import pandas as pd

import assistant

HERE = Path(__file__).parent
results = []


def check(piece, passed, message):
    results.append(passed)
    print(f"{'DONE ' if passed else 'TO DO'}  Piece {piece}: {message}")


def tidy(text):
    return " ".join(str(text).lower().split())


# Piece 1: the chunking
page = " ".join(f"Sentence {number} of the sample page says something about leave." for number in range(1, 61))   # 540 words
try:
    pieces = [piece for piece in assistant.chunk(page) if piece.strip()]
    sizes = [len(piece.split()) for piece in pieces]
    kept = all(f"Sentence {number} of" in " ".join(pieces) for number in range(1, 61))
    problem = ("it returns the whole page as one piece" if len(pieces) < 2 else
               f"its largest piece has {max(sizes)} words (keep pieces under 300)" if max(sizes) > 300 else
               f"its smallest piece has {min(sizes)} words (a piece that small has no context)" if min(sizes) < 10 else
               "some of the page's text is missing from the pieces" if not kept else "")
    check(1, not problem, f"chunk() cuts a 540-word page into {len(pieces)} pieces" if not problem else f"chunk(): {problem}")
except Exception as error:
    check(1, False, f"chunk() stopped with {type(error).__name__}: {error}")

# Piece 2: retrieval
seen = {}


def pretend_find(question, how="hybrid", k=3, where=None, name=None):
    seen.update(how=how, k=k, where=where or "")
    return [{"id": f"x-{number}", "document": "x.pdf", "page": number, "title": "x", "text": "x", "chunking": assistant.CHUNKING, "score": 1.0}
            for number in range(1, k + 1)]


real_find, assistant.find = assistant.find, pretend_find
try:
    found = assistant.retrieve("How much leave can I take?")
    problem = ("it does not call find()" if not seen else
               f"it returns {len(found)} record{'s' if len(found) != 1 else ''} (give the model between 2 and 8)" if not 2 <= len(found) <= 8 else
               "it has lost the filter on CHUNKING, so it would search other sessions' records" if assistant.CHUNKING not in seen["where"] else "")
    check(2, not problem, f"retrieve() returns {len(found)} records, searching by {seen.get('how')}" if not problem else f"retrieve(): {problem}")
except Exception as error:
    check(2, False, f"retrieve() stopped with {type(error).__name__}: {error}")
assistant.find = real_find

# Piece 3: the grounded prompt
prompt, low = assistant.ANSWER_PROMPT, assistant.ANSWER_PROMPT.lower()
missing = [name for name, present in {
    "that only the sources may be used": "only" in low and "source" in low,
    "how to cite a source, with square brackets": "[" in prompt and "]" in prompt,
    "the exact sentence for when the sources do not hold the answer": assistant.NOT_FOUND.lower() in low}.items() if not present]
words = len(prompt.split())
check(3, words >= 40 and not missing, f"the prompt is {words} words long"
      + (" (aim for at least 40)" if words < 40 else "") + ("" if not missing else ". It does not say " + "; or ".join(missing)))

# Piece 4: the test questions
questions = pd.read_csv(HERE / "questions.csv", dtype=str).fillna("").to_dict("records")
with_quote = [row for row in questions if row["quote"].strip()]
without = [row for row in questions if not row["quote"].strip()]
problems = []
if len(with_quote) < 12:
    problems.append(f"{len(with_quote)} question{'' if len(with_quote) == 1 else 's'} with a quote (write at least 12)")
if len(without) < 3:
    problems.append(f"{len(without)} question{'' if len(without) == 1 else 's'} the documents cannot answer (write at least 3, and leave their quote empty)")
if any(not row["expected"].strip() for row in with_quote):
    problems.append("a question with a quote has no expected answer")
if with_quote and not problems:
    from ingest import DOCUMENTS, read_pages
    texts = {}
    for row in with_quote:
        path = DOCUMENTS / row["document"]
        if not path.is_file():
            problems.append(f"no file called {row['document']!r} in the documents folder")
            continue
        if row["document"] not in texts:
            texts[row["document"]] = {str(number): tidy(text) for number, text in read_pages(path)}
        if tidy(row["quote"]) not in texts[row["document"]].get(row["page"].strip(), ""):
            problems.append(f"the quote {row['quote'][:40]!r} is not on page {row['page']} of {row['document']}")
check(4, not problems, f"questions.csv has {len(questions)} questions, and every quote is on the page it names"
      if not problems else "questions.csv: " + "; ".join(problems[:4]) + (f"; and {len(problems) - 4} more" if len(problems) > 4 else ""))

# Piece 5: the checks
sources = [{"title": "Guide, page 4", "text": "You may take up to 12 weeks\nof FMLA leave in a 12-month period."},
           {"title": "Guide, page 9", "text": "Your employer must tell you whether the leave is designated as FMLA leave."}]
row = {"question": "How much FMLA leave can I take?", "expected": "Up to 12 weeks", "quote": "up to 12 weeks of FMLA leave"}
no_row = {"question": "What is the weather today?", "expected": "", "quote": ""}
cases = {
    "the quote is in a cited source, across a line break": (row, {"text": "Up to 12 weeks [1].", "sources": sources, "cited": [1]},
                                                             {"retrieved": True, "cited_right": True, "declined": False}),
    "the quote is in the sources, but the answer cited another one": (row, {"text": "Up to 12 weeks [2].", "sources": sources, "cited": [2]},
                                                                      {"retrieved": True, "cited_right": False, "declined": False}),
    "the quote is not in the sources": (row, {"text": "It depends [1].", "sources": sources[1:], "cited": [1]},
                                        {"retrieved": False, "cited_right": False, "declined": False}),
    "the answer cites nothing": (row, {"text": "Up to 12 weeks.", "sources": sources, "cited": []},
                                 {"retrieved": True, "cited_right": False, "declined": False}),
    "the assistant declines, in different capitals and with a space after": (
        no_row, {"text": assistant.NOT_FOUND.upper() + " ", "sources": sources, "cited": []}, {"retrieved": None, "cited_right": None, "declined": True}),
    "a question with no quote gets an answer anyway": (no_row, {"text": "It is sunny [1].", "sources": sources, "cited": [1]},
                                                       {"retrieved": None, "cited_right": None, "declined": False}),
}
wrong = []
for name, (case_row, result, expected) in cases.items():
    try:
        got = assistant.check_answer(case_row, result)
        if any(got.get(key) is not value for key, value in expected.items()):
            wrong.append(name)
    except Exception as error:
        wrong.append(f"{name} ({type(error).__name__})")
check(5, not wrong, "check_answer passes every test" if not wrong else "check_answer gets these wrong: " + "; ".join(wrong))

done = sum(results)
print()
print(f"{done} of {len(results)} pieces done." + (" Run `python ingest.py`, then `python run_scorecard.py`." if done == len(results) else ""))
