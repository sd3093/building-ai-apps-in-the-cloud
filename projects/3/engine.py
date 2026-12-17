"""The supplied engine for Project 3. It answers a question with your pieces from assistant.py.

You should not need to change this file, but do read it: it shows where each of
your pieces is used, and what is written to the log.
"""
import json
import re
import time
from datetime import datetime
from pathlib import Path

from bootcamp import ask, stream

import assistant

HERE = Path(__file__).parent
LOG = HERE / "outputs" / "log.jsonl"
BLOCKED = "No answer: Azure's content filter refused this question together with its sources."


def build_prompt(question, sources):
    """The sources, numbered from 1, followed by the question."""
    numbered = "\n\n".join(f"[{number}] {source['title']}\n{source['text']}" for number, source in enumerate(sources, start=1))
    return f"SOURCES:\n{numbered}\n\nQUESTION: {question}"


def cited_numbers(text, how_many):
    """The source numbers that appear in the answer as [1], [2] and so on."""
    return sorted({int(number) for number in re.findall(r"\[(\d+)\]", text) if 1 <= int(number) <= how_many})


def log(entry):
    """Add one line to outputs/log.jsonl: what was asked, what was read, what was answered."""
    LOG.parent.mkdir(exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as file:
        file.write(json.dumps({"time": datetime.now().isoformat(timespec="seconds")} | entry) + "\n")


def result_for(question, sources, text, started, reply=None):
    result = {"question": question, "text": text, "sources": sources, "cited": cited_numbers(text, len(sources)),
              "seconds": round(time.perf_counter() - started, 1),
              "tokens": (reply.input_tokens + reply.output_tokens) if reply else None, "cost": reply.cost if reply else None}
    log({key: result[key] for key in ("question", "text", "cited", "seconds", "tokens", "cost")}
        | {"sources": [source["id"] for source in sources]})
    return result


def answer(question, cache=True):
    """Retrieve with piece 2, then answer with piece 3."""
    started = time.perf_counter()
    sources = assistant.retrieve(question)                                                         # piece 2
    try:
        reply = ask(build_prompt(question, sources), instructions=assistant.ANSWER_PROMPT, cache=cache)  # piece 3
    except RuntimeError as problem:
        if not refused(problem):
            raise
        return result_for(question, sources, BLOCKED, started) | {"blocked": True, "why": str(problem)}
    return result_for(question, sources, reply.text, started, reply)


def refused(problem):
    """True when Azure's content filter refused the request. Real documents can set it off: see the README."""
    return "content filter" in str(problem)


def answer_live(question):
    """The same, for the app: returns the sources and a stream of the answer's text, piece by piece."""
    sources = assistant.retrieve(question)
    return sources, stream(build_prompt(question, sources), instructions=assistant.ANSWER_PROMPT)
