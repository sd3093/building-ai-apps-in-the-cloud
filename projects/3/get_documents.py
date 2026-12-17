"""Fetch the project's documents from the agencies that publish them.

    python get_documents.py

The two guides are works of the United States government and are in the public
domain. They are already in the documents folder of the course repository, so you
only need this script to fetch a fresh copy, or after adding a document of your
own to documents.json.
"""
import json
from pathlib import Path

import requests

HERE = Path(__file__).parent
FOLDER = HERE / "documents"

if __name__ == "__main__":
    FOLDER.mkdir(exist_ok=True)
    for entry in json.loads((HERE / "documents.json").read_text(encoding="utf-8")):
        path = FOLDER / entry["file"]
        if path.is_file():
            print("already here:", path.name)
            continue
        response = requests.get(entry["url"], timeout=120, headers={"User-Agent": "Mozilla/5.0 (course download)"})
        if response.status_code != 200 or not response.content.startswith(b"%PDF"):
            print(f"COULD NOT FETCH {entry['file']} (status {response.status_code}). Open {entry['url']} in a browser and save it as documents/{entry['file']}")
            continue
        path.write_bytes(response.content)
        print(f"fetched: {path.name} ({len(response.content) / 1_000_000:.1f} MB) from {entry['publisher']}")
