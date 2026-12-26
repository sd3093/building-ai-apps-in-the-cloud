"""Project 1: the claims tracker. This file holds the five pieces you write.

Each piece below works, but only just. Your job is to make each one good enough
for a real claims desk. Part 1 of the brief gets all five working, and Parts 2 and 3
come back to them. Run `python check_project.py` at any time to see where you stand.
"""
from typing import Optional

from pydantic import BaseModel

from bootcamp import ask, days_between, read_date, same_number, same_text

# ---------------------------------------------------------------------------
# PIECE 1: the claim schema
# Three fields are a start. Open a form in data/forms and add the fields a
# claims desk needs: who is claiming, what happened, every amount, and whether
# it was signed. Keep these three names: the supplied files use them.
#
# Part 3 of the brief adds three more fields. Give them these exact names:
#   category   the team that handles the claim: "road", "on_board" or "station"
#   urgency    "urgent" or "normal"
#   summary    one sentence for the colleague who picks the claim up
# ---------------------------------------------------------------------------


class Claim(BaseModel):
    claimant_name: str
    incident_date: Optional[str]       # as written on the form, or None if the box is empty
    amount_claimed: Optional[str]      # as written on the form, or None if the box is empty


# ---------------------------------------------------------------------------
# PIECE 2: the extraction prompt
# One line is a start. Say what the form is, what each field means, and what
# to do with an empty box or handwriting that cannot be read.
# ---------------------------------------------------------------------------

PROMPT = "Read this claim form and fill in the fields."


def extract_claim(path):
    """Read one form into a Claim. You should not need to change this function."""
    answer = ask(PROMPT, image=path, schema=Claim, cache=True)     # answer.cost is what this call cost
    return answer.data


# ---------------------------------------------------------------------------
# PIECE 3: amount and date clean-up
# People write "$1,250.00", "1250", "USD 1,250" and "N/A", and they write
# "03/04/2026", "March 4, 2026" and "3/4/26". A tracker needs one number and
# one date format. Make these two functions do that.
#
# clean_amount: take away what is not part of the number before float() reads
#   it. text.replace("$", "") is the text without dollar signs, and
#   text.strip() is the text without spaces at its ends. You need two or
#   three more lines, no more.
# clean_date: you do not have to work dates out yourself. read_date() from the
#   course helper reads the common ways of writing a date. Tell it which comes
#   first on these forms, the month or the day: read_date(text, month_first=True)
#   or read_date(text, month_first=False). The forms are from the United States.
# ---------------------------------------------------------------------------


def clean_amount(text):
    """Turn what was written into a number, or None if there is no amount."""
    if text is None:
        return None
    try:
        return float(text)
    except ValueError:              # float() could not read the text as a number
        return None


def clean_date(text):
    """Turn what was written into YYYY-MM-DD, or None if there is no date."""
    if text:
        return text
    return None


# ---------------------------------------------------------------------------
# PIECE 4: follow-up rules
# One rule is a start. Decide which claims a person must look at, and give the
# reason in words a colleague would understand. Aim for at least three rules.
# Start with the plain ones: an amount over LIMIT, a form that is not signed.
# Then run the tracker: it lists the problem forms your rules missed. Two
# helpers for the harder rules:
#   same_number(a, b)             True when two amounts match to the cent
#   days_between(first, second)   the days from one cleaned date to a later one
# The form itself states one rule: claims must be filed within two years.
#
# LIMIT is the largest claim this desk settles without a second look. No form
# in this batch crosses it: the largest total is $2,235. Once you have a rule
# that uses LIMIT, set it to 1500 and run the tracker: two forms cross it.
# Then set it back to 2500.
# ---------------------------------------------------------------------------

LIMIT = 2500.00


def review_reasons(claim):
    """Why a person must look at this claim, as a list of reasons. An empty list means no one needs to."""
    reasons = []
    if clean_amount(claim.amount_claimed) is None:
        reasons.append("no readable amount")
    return reasons


# ---------------------------------------------------------------------------
# PIECE 5: the accuracy check
# This compares two fields exactly. Decide what "right" means for each of your
# fields (is "denise carter" the same as "Denise Carter"?) and check at least
# five of them. Two helpers from Session 5 do the comparing:
#   same_text(a, b)     True when two texts match, whatever their capitals, spaces and punctuation
#   same_number(a, b)   True when two amounts match to the cent, or both are missing
# `truth` is the answer key's entry for the form. Open data/answer_key.json
# to see the names it uses. Part 3 adds category and urgency to this check:
# the answer key holds both.
# ---------------------------------------------------------------------------


def score_claim(claim, truth):
    """True or False for each field you check, given the answer key's entry for this form."""
    return {
        "claimant_name": claim.claimant_name == truth["claimant_name"],
        "amount_claimed": clean_amount(claim.amount_claimed) == truth["amount_claimed"],
    }
