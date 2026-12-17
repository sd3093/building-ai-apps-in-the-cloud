"""Put the project's documents into your search index: read, cut with your piece 1, embed, upload.

    python ingest.py
    python ingest.py --only telework_and_remote_work_guide.pdf      (one document, for a quick experiment)

It reads every PDF in the documents folder, page by page. Run it again whenever
you change chunk() in assistant.py or add a document. Your old records are removed first.
"""
import argparse
import json
import re
from pathlib import Path

from pypdf import PdfReader

from bootcamp.search import count, create_index, remove, upload

import assistant

HERE = Path(__file__).parent
DOCUMENTS = HERE / "documents"


def titles():
    """A readable title for each file, from documents.json where it has one."""
    listed = json.loads((HERE / "documents.json").read_text(encoding="utf-8"))
    return {entry["file"]: entry["title"] for entry in listed}


def read_pages(path):
    """The text of each page of a PDF, as (page number, text) pairs. Pages with no text are left out."""
    pages = []
    for number, page in enumerate(PdfReader(str(path)).pages, start=1):
        text = (page.extract_text() or "").strip()
        if len(text.split()) >= 5:
            pages.append((number, text))
    return pages


def records(only=None):
    known = titles()
    made = []
    for path in sorted(DOCUMENTS.glob("*.pdf")):
        if only and path.name != only:
            continue
        stem = re.sub(r"[^A-Za-z0-9_]+", "_", path.stem)
        title = known.get(path.name, path.stem.replace("_", " ").replace("-", " "))
        for page, text in read_pages(path):
            pieces = [piece for piece in assistant.chunk(text) if piece and piece.strip()]      # piece 1
            for number, piece in enumerate(pieces, start=1):
                made.append({"id": f"{assistant.CHUNKING}-{stem}-{page:03d}-{number:02d}", "document": path.name, "page": page,
                             "title": f"{title}, page {page}", "text": piece, "chunking": assistant.CHUNKING})
    return made


if __name__ == "__main__":
    if not list(DOCUMENTS.glob("*.pdf")):
        raise SystemExit("There are no PDFs in the documents folder. Run `python get_documents.py` first, or add your own.")
    parser = argparse.ArgumentParser()
    parser.add_argument("--only", help="the name of one file in the documents folder, to ingest just that one")
    only = parser.parse_args().only
    if only and not (DOCUMENTS / only).is_file():
        raise SystemExit(f"There is no file called {only} in the documents folder.")
    mine = f"chunking eq '{assistant.CHUNKING}'" + (f" and document eq '{only}'" if only else "")
    made = records(only)
    create_index()
    print("Removed", remove(mine), "old records")
    print("Uploaded", upload(made), "records from", len({record["document"] for record in made}), "documents")
    print("Your index now holds", count(mine, wait_for=len(made)), "records for this project")
    words = sorted(len(record["text"].split()) for record in made)
    print("Words in a piece: smallest", words[0], "| middle", words[len(words) // 2], "| largest", words[-1])
