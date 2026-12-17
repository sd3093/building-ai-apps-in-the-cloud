"""Project 3: the policy assistant. This file holds four of the five pieces you write.

Each piece below works, but only just. Your job is to make each one good enough
that you would trust the assistant with a colleague's question. The fifth piece
is the file questions.csv. Run `python check_project.py` at any time to see
where you stand.
"""
from bootcamp.search import find

CHUNKING = "project3"                    # the name your project's records carry in your index. Leave it as it is.
NOT_FOUND = "The documents do not say."  # the one sentence the assistant uses when it cannot answer


# ---------------------------------------------------------------------------
# PIECE 1: the chunking
# One piece for each page is a start. Real pages hold several topics, and a
# rule can run over a page break. Decide the size of a piece and how much
# each piece repeats from the one before. Session 17 has the code.
# After you change this, run `python ingest.py` to rebuild your records.
# ---------------------------------------------------------------------------


def chunk(page_text) -> list:
    """Cut the text of one page into the pieces that are stored and searched."""
    return [page_text]


# ---------------------------------------------------------------------------
# PIECE 2: retrieval
# One keyword match is a start. Choose the way of searching and how many
# records the model may read, and keep the filter so only this project's
# records are searched. Session 16 compares the ways. Your scorecard will
# tell you whether a change helped.
# ---------------------------------------------------------------------------


def retrieve(question) -> list:
    """The records the model is allowed to read for this question."""
    return find(question, how="keyword", k=1, where=f"chunking eq '{CHUNKING}'")


# ---------------------------------------------------------------------------
# PIECE 3: the grounded prompt
# One line is a start. Say who the assistant is and who it serves, that it
# may use only the numbered sources, how to cite them, how long an answer
# should be, and the exact sentence to use when the sources do not hold the
# answer. The supplied engine adds the numbered sources and the question.
# ---------------------------------------------------------------------------

ANSWER_PROMPT = "Answer the question."


# ---------------------------------------------------------------------------
# PIECE 4 is the file questions.csv: your fifteen test questions.
# ---------------------------------------------------------------------------


# ---------------------------------------------------------------------------
# PIECE 5: the checks
# An exact comparison is a start, and it only covers one of the three checks.
# `row` is one line of questions.csv. `result` is what the engine returns:
#     result["text"]     the answer
#     result["sources"]  the records the model was given, each with "title" and "text"
#     result["cited"]    the numbers of the sources the answer cited, counting from 1
# Return True or False for each check, or None where a check does not apply:
# a question with no quote has nothing to retrieve or cite.
# Text read from a PDF breaks lines in odd places. Session 18 has the code.
# ---------------------------------------------------------------------------


def check_answer(row, result) -> dict:
    """Three checks on one answer."""
    return {"retrieved": None,                              # is the quote somewhere in the sources?
            "cited_right": None,                            # is the quote in a source the answer cited?
            "declined": result["text"] == NOT_FOUND}        # did the assistant say it could not answer?
