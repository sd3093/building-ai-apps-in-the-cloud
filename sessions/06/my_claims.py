"""The claim reader for Session 6. The notebook and the web app both import this file."""
from typing import Optional

from pydantic import BaseModel

from bootcamp import ask

LIMIT = 300.00   # a claim above this amount goes to a person


class Claim(BaseModel):
    claimant_name: str
    order_number: str               # starts with LH-
    delivery_date: str              # as YYYY-MM-DD
    item: str
    damage: str                     # what the customer says was damaged
    amount_claimed: Optional[float]  # None when the box is empty


PROMPT = """Read this delivery damage claim form and fill in the fields.
Copy names and the order number exactly as written. Write the date as YYYY-MM-DD.
amount_claimed is a plain number. If the amount box is empty, leave amount_claimed empty: do not guess."""


def extract_claim(path):
    """Read one claim form into a Claim."""
    return ask(PROMPT, image=path, schema=Claim, cache=True).data


def review_reasons(claim):
    """Why a person must look at this claim. An empty list means no one needs to."""
    reasons = []
    if claim.amount_claimed is None:
        reasons.append("no amount claimed")
    elif claim.amount_claimed > LIMIT:
        reasons.append(f"amount over £{LIMIT:.0f}")
    return reasons
