"""Check that the app has what it needs before you put it on the web. It prints no keys.

    python deploy/selfcheck.py          (from the projects/3 folder)

It looks for the six settings, counts your project's records in the search index,
and asks the model one short question. The app on the web uses the same six settings,
the same records and the same model, so what passes here will work there.
"""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))     # so that assistant.py is found

NAMES = ["AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_CHAT_DEPLOYMENT",
         "AZURE_SEARCH_ENDPOINT", "AZURE_SEARCH_API_KEY", "AZURE_SEARCH_INDEX"]

if __name__ == "__main__":
    from bootcamp import ask, settings
    from bootcamp.search import count

    import assistant

    have = settings()
    missing = [name for name in NAMES if not have.get(name)]
    print("Settings   ", "all six are set" if not missing else "MISSING: " + ", ".join(missing))
    if missing:
        raise SystemExit(1)
    records = count(f"chunking eq '{assistant.CHUNKING}'")
    print("Search     ", records, "records for this project" if records else "records: run `python ingest.py` first")
    started = time.perf_counter()
    reply = ask("Reply with the single word: ready")
    print("Model      ", f"answered in {time.perf_counter() - started:.1f} seconds: {reply.text[:40]!r}")
