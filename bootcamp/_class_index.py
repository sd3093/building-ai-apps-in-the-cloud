"""The records in the class search index, made the way Sessions 17 and 19 describe. You do not need to read this.

The instructor loads these into the class index with tools/class_index.py. With BOOTCAMP_OFFLINE=1 the
stand-in index is filled from the same functions, so every notebook finds the same cuts.

    Larkfield library (Sessions 16 to 18):  page, big, small, titled
    Project 3's two guides (Session 19 on):  p3-page, p3-medium, p3-small
"""
import json
import re
from pathlib import Path

from . import LIBRARY, REPO

PROJECT3 = REPO / "projects" / "project-3-policy-assistant-learner-version"

# Each Project 3 cut: (size of a piece in words, words repeated from the piece before). None keeps the whole page.
PROJECT3_CUTS = {"p3-page": None, "p3-medium": (120, 25), "p3-small": (60, 10)}


def chunk_words(text, size, overlap=0):
    """Cut a text into pieces of `size` words. Each piece repeats the last `overlap` words of the one before."""
    words = text.split()
    pieces = []
    start = 0
    while start < len(words):
        pieces.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
        start = start + size - overlap
    return pieces


def larkfield_records():
    """The library cut four ways: page, big (300 words of a document), small (50 words) and titled (small, with the heading)."""
    pages = [json.loads(line) for line in (LIBRARY / "pages.jsonl").read_text(encoding="utf-8").splitlines()]
    records = [page | {"chunking": "page"} for page in pages]

    documents = {}
    for page in pages:
        documents.setdefault(page["document"], []).append(page)
    for name, its_pages in documents.items():
        whole = "\n\n".join(page["text"] for page in its_pages)
        for number, piece in enumerate(chunk_words(whole, 300), start=1):
            records.append({"id": f"big-{name.rsplit('.', 1)[0]}-{number:03d}", "document": name, "page": 0, "title": "",
                            "text": piece, "chunking": "big"})

    for chunking, keep_title in [("small", False), ("titled", True)]:
        for page in pages:
            for number, piece in enumerate(chunk_words(page["text"], 50, 10), start=1):
                records.append({"id": f"{chunking}-{page['id']}-{number:02d}", "document": page["document"], "page": page["page"],
                                "title": page["title"] if keep_title else "", "text": piece, "chunking": chunking})
    return records


def read_pages(path):
    """The text of each page of a PDF, as (page number, text) pairs. The same as projects/project-3-policy-assistant-learner-version/documents.py."""
    from pypdf import PdfReader
    pages = []
    for number, page in enumerate(PdfReader(str(path)).pages, start=1):
        text = (page.extract_text() or "").strip()
        if len(text.split()) >= 5:
            pages.append((number, text))
    return pages


def project3_records(cuts=PROJECT3_CUTS):
    """The two guides in projects/project-3-policy-assistant-learner-version/documents, cut each of the three ways."""
    listed = json.loads((PROJECT3 / "documents.json").read_text(encoding="utf-8"))
    titles = {entry["file"]: entry["title"] for entry in listed}
    records = []
    for path in sorted((PROJECT3 / "documents").glob("*.pdf")):
        stem = re.sub(r"[^A-Za-z0-9_]+", "_", path.stem)
        title = titles.get(path.name, path.stem.replace("_", " "))
        for page, text in read_pages(path):
            for chunking, cut in cuts.items():
                pieces = [text] if cut is None else chunk_words(text, *cut)
                for number, piece in enumerate(pieces, start=1):
                    records.append({"id": f"{chunking}-{stem}-{page:03d}-{number:02d}", "document": path.name, "page": page,
                                    "title": f"{title}, page {page}", "text": piece, "chunking": chunking})
    return records


def all_records():
    """Every record of the class index."""
    found = larkfield_records()
    if (PROJECT3 / "documents.json").is_file():
        found += project3_records()
    return found
