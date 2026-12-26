"""Read one form with Azure Document Intelligence, and put what comes back beside what your tracker read.

    python read_with_service.py form_03_hand_clean.jpg

Supplied: you do not need to change it. Part 4 of the brief uses it on three forms.

No prebuilt Document Intelligence model knows this form, so this uses the layout model, as Session 5
did. The layout model returns the words and the tables it found. It does not return named fields.
"""
import sys
from pathlib import Path

import claims
from bootcamp import contains, read_document
from run_tracker import FORMS


def main():
    if len(sys.argv) != 2:
        print("Name one form, for example: python read_with_service.py form_03_hand_clean.jpg")
        return
    path = FORMS / sys.argv[1]
    if not path.is_file():
        path = Path(sys.argv[1])                    # a file of your own, named with its folder
    if not path.is_file():
        print("No such form:", sys.argv[1])
        return

    # 1. The service
    document = read_document(path, model="layout")
    cells = 0
    for table in document.tables:
        for row in table:
            cells += len(row)
    print("THE SERVICE: Azure Document Intelligence, layout model")
    print("  ", len(document.text.split()), "words |", len(document.tables), "tables |", cells, "table cells |",
          len(document.fields), "named fields")
    print()
    print(document.text)

    # 2. Your tracker
    claim = claims.extract_claim(path)
    print()
    print("YOUR TRACKER: the model, with your schema and your prompt")
    for name, value in claim.model_dump().items():
        print("  ", name, "|", value)

    # 3. Side by side: did the service read the words your tracker put in each field?
    print()
    print("SIDE BY SIDE")
    for name, value in claim.model_dump().items():
        if name in ("category", "urgency", "summary"):         # these are your tracker's own words, not the form's
            continue
        if isinstance(value, str) and value:
            if contains(document.text, value):
                print("  ", name, "| the service read these words too")
            else:
                print("  ", name, "| not in the service's words as your tracker wrote them")
    print()
    print("The service found the words. It did not say which box each one came from: that part is your schema and prompt.")


if __name__ == "__main__":          # run only when you start this file yourself
    main()
