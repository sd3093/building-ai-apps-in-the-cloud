"""A stand-in for the Azure services, used only by automated checks.

Set BOOTCAMP_OFFLINE=1 and no call leaves this computer. The stand-in answers
with simple keyword rules, so notebooks run top to bottom and their sums add up.
It proves the code runs; it says nothing about how good a real model is.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from collections import Counter
import typing
from pathlib import Path
from types import SimpleNamespace

CATEGORY_WORDS = {
    "delivery": ["deliver", "driver", "courier", "slot", "doorstep", "hallway", "arrive", " van ", "dent", "crushed",
                 "scratched", "broken", "entrega", "repartidor", "llegó", "paquete", "portal", "retraso"],
    "order_status": ["tracking", "dispatch", "processing", "shipped", "ship?", "warehouse", "half of order",
                     "one box of two", "came without", "in stock?", "seguimiento", "almacén", "procesando", "mitad"],
    "product_fault": ["stopped working", "noise", "leaking", "error code", "trips the", "rocks", "split", "seam",
                      "drawers", "sags", "screws", "fittings", "missing the power", "instructions", "one door",
                      "funcionar", "pierde agua", "tornillos", "pata", "cajones"],
    "returns_refunds": ["refund", "return", "exchange", "swap", "collect", "money has not", "reembolso", "devol",
                        "cambiar", "recojan"],
    "other": ["points", "thank", "store", "charged", "instalments", "guarantee", "parking", "service from",
              "puntos", "gracias", "tienda", "cobrado", "cargo"],
}
URGENT_WORDS = ["tonight", "tomorrow", "today", "hospital", "insulin", "burning", "flooded", "dangerous", "not safe",
                "overdrawn", "rent", "newborn", "wedding", "fire exit", "collapsed", "glass", "wheelchair", "no money",
                "nowhere to sleep", "unpaid leave", "peligroso", "quemado", "alquiler", "insulina", "cristales"]
MARKERS = ["MESSAGE:", "Message:", "COMPLAINT:", "Complaint:", "TEXT:", "Text:", "MESSAGES:", "DOCUMENT:", "POSTING:", "REPLY:"]


def _subject(prompt: str) -> str:
    """The part of a prompt that holds the material, not the instructions."""
    for marker in MARKERS:
        if marker in prompt:
            return prompt.rsplit(marker, 1)[1]
    blocks = [block for block in prompt.split("\n\n") if block.strip()]
    if not blocks:
        return prompt
    lists = [len(re.findall(r"^\s*\d+[.)]\s", block, re.M)) for block in blocks]
    return blocks[lists.index(max(lists))] if max(lists) >= 2 else blocks[-1]


def _pick(text: str, options: list[str], field: str = "") -> str:
    """Choose one of the allowed values with keyword rules."""
    low = " " + text.lower() + " "
    wanted = {option.lower(): option for option in options}
    if {"en", "es"} <= set(wanted):
        spanish = sum(word in low.split() for word in ["el", "la", "que", "de", "mi", "no", "pedido", "hace", "días"]) >= 2
        return wanted["es"] if spanish else wanted["en"]
    if {"required", "preferred"} <= set(wanted):
        soft = ["useful", "desirable", "nice to have", "preferred", "welcome", "a plus", "ideally"]
        return wanted["preferred"] if any(word in low for word in soft) else wanted["required"]
    if {"urgent", "normal"} <= set(wanted):
        return wanted["urgent"] if any(word in low for word in URGENT_WORDS) else wanted["normal"]
    if {"positive", "negative"} <= set(wanted):
        if any(word in low for word in ["thank", "great", "helpful", "impressed"]):
            return wanted["positive"]
        return wanted["negative"] if any(word in low for word in ["not", "late", "broken", "still", "never"]) else wanted.get("neutral", options[0])
    scores = {name: sum(low.count(word) for word in words) for name, words in CATEGORY_WORDS.items() if name in wanted}
    if scores and max(scores.values()) > 0:
        return wanted[max(scores, key=scores.get)]
    for option in options:
        if option.lower() in low:
            return option
    return options[int(hashlib.md5(text.encode()).hexdigest(), 16) % len(options)] if field == "theme" else options[0]


def _answer_key(hint: str | None) -> dict:
    """For a document picture, the known answers stored beside it (offline only)."""
    match = re.search(r"\[image: (.+?)\]", hint or "")
    if not match:
        return {}
    path = Path(match.group(1))
    for folder in [path.parent, path.parent.parent]:
        key, hidden = folder / "answer_key.json", folder / ".offline_text.json"
        if key.is_file() or hidden.is_file():
            known = json.loads(key.read_text()).get(path.name, {}) if key.is_file() else {}
            if hidden.is_file():
                known = known | json.loads(hidden.read_text()).get(path.name, {})
            return known
    return {}


def _value(name: str, kind, text: str, known: dict):
    """A believable value for one field of a schema."""
    origin = typing.get_origin(kind)
    args = typing.get_args(kind)
    written = known.get("_written") or {}
    if name in written and (kind is str or str in args):          # a box copied as the person wrote it
        return written[name]
    if origin is typing.Union or str(origin) == "<class 'types.UnionType'>":      # Optional[...]
        inner = [arg for arg in args if arg is not type(None)][0]
        if name in known:
            return known[name]
        if typing.get_origin(inner) is typing.Literal:
            return _value(name, inner, text, known)
        order = re.search(r"\bLH-\d{6}\b", text) if "order" in name else None
        return order.group(0) if order else None
    if name in known and known[name] is not None and origin not in (list,):
        return known[name]
    if origin is typing.Literal:
        return _pick(text, list(args), name)
    if origin is list:
        if name in known:
            return known[name]
        inner = args[0] if args else str
        if hasattr(inner, "model_fields"):
            numbered = re.findall(r"^\s*(\d+|C\d{4})[.:)]\s+(.+)$", text, re.M)
            if numbered:
                wants_all = not any(word in name for word in ("finding", "quote", "example", "theme"))
                return [_fill(inner, line, {"number": int(n) if n.isdigit() else n, "id": int(n) if n.isdigit() else n,
                                            "complaint_id": n, "quote": " ".join(line.split()[:8]).rstrip(".,")})
                        for n, line in (numbered if wants_all else numbered[:3])]
            bullets = _bullets(text)
            if len(bullets) >= 3:      # a document with bullet lists, such as a job posting: one record per bullet
                return [_fill(inner, heading + " " + line, {"quote": line, "name": " ".join(line.split()[:4]).rstrip(".,:"),
                                                            "text": line}) for heading, line in bullets]
            return [_fill(inner, text, {key: value for key, value in known.items() if key in ("complaint_id", "quote")})]
        quote = " ".join(text.split()[:8])
        return [quote] if inner is str and quote else []
    if hasattr(kind, "model_fields"):
        return _fill(kind, text, known.get(name, {}) if isinstance(known.get(name), dict) else {})
    if kind is bool:
        if "contact" in name or "personal" in name:
            return bool(re.search(r"[\w.]+@[\w.]+\.\w+|\b07\d{3} \d{6}\b", text))
        return any(word in text.lower() for word in URGENT_WORDS)
    if kind in (int, float):
        numbers = re.findall(r"\d+(?:\.\d+)?", text)
        return kind(float(numbers[0])) if numbers else kind(0)
    if "summary" in name or "reason" in name or "why" in name:
        return " ".join(text.split()[:14])
    if "quote" in name or "evidence" in name:
        return " ".join(text.split()[:8])
    return " ".join(text.split()[:5])


def _bullets(text: str) -> list[tuple[str, str]]:
    """Each bullet in a document, as (the heading it sits under, the bullet's first line)."""
    found, heading = [], ""
    for line in text.splitlines():
        if re.match(r"^\s*[-*•]\s+\S", line):
            found.append((heading, re.sub(r"^\s*[-*•]\s+", "", line).strip()))
        elif line.strip() and not line.startswith(" "):
            heading = line.strip()
    return found


def _fill(schema, text: str, known: dict) -> dict:
    return {name: _value(name, info.annotation, text, known) for name, info in schema.model_fields.items()}


def _coach(schema, prompt: str):
    """Answers for the resume coach in Project 2: requirements from a posting, evidence and rewrites from a resume."""
    fields = getattr(schema, "model_fields", {})
    # a list asked for as schema=list[Requirement] arrives wrapped, with its records in one field called items
    listed = {"ListOfRequirement": "requirements", "ListOfMatch": "matches", "ListOfRewrite": "rewrites"}.get(
        getattr(schema, "__name__", ""))
    if listed and "items" in fields:
        fields = {listed: fields["items"]}
    resume = prompt.rsplit("RESUME:", 1)[1].strip("# \n") if "RESUME:" in prompt else ""
    lines = [line.strip(" •-") for line in resume.splitlines()]
    words = lambda text: set(re.findall(r"[a-z]{4,}", text.lower()))
    if "requirements" in fields and "POSTING:" in prompt:
        inner = typing.get_args(fields["requirements"].annotation)[0]
        posting = prompt.rsplit("POSTING:", 1)[1]
        posting = posting.split("CONDITIONS OF EMPLOYMENT", 1)[-1]
        bullets = [line.strip()[2:] for line in posting.splitlines() if line.strip().startswith("- ")]
        return {"items" if listed else "requirements": [_fill(inner, bullet, {"text": bullet}) for bullet in bullets[:12]]}
    if "matches" in fields and resume:
        matches = []
        for number, requirement in re.findall(r"^(\d+)\. (.+)$", prompt.split("RESUME:")[0], re.M):
            best = max(range(len(lines)), key=lambda index: len(words(lines[index]) & words(requirement)), default=0)
            shared = len(words(lines[best]) & words(requirement)) if lines else 0
            quote = lines[best] if shared >= 2 else None
            if quote and len(matches) == 0 and best + 1 < len(lines) and lines[best + 1]:
                quote = f"{quote} {lines[best + 1]}"            # a quote that runs across a line break, as a model would give it
            matches.append({"number": int(number), "met": "yes" if shared >= 3 else "partly" if shared == 2 else "no",
                            "quote": quote, "note": f"stand-in: {shared} shared words"})
        quoted = [match for match in matches if match["quote"]]
        if len(quoted) >= 3:
            quoted[-1]["quote"] += " and led a team of twelve"   # one invented quote, so that the quote check has work to do
        return {"items" if listed else "matches": matches}
    if "rewrites" in fields and resume:
        long_lines = [line for line in lines if len(line.split()) >= 8]
        return {"items" if listed else "rewrites": [
            {"original": line, "rewritten": line.rstrip(".") + ", described in the posting's terms.",
             "why": "stand-in suggestion"} for line in long_lines[2:4]]}
    return None


STOP = set("a an and or the of to in for with on at by from as is are be do does did can how what when where which who will i my me "
           "we you your it if this that there their our was were has have had not no yes".split())


def _content_words(text: str) -> set:
    return {word[:6] for word in re.findall(r"[a-z0-9]{3,}", text.lower())} - STOP


def _grounded(prompt: str) -> str | None:
    """Stand-in answers for the document assistant: answer from numbered sources, or mark answers against expected ones."""
    if "EXPECTED:" in prompt and "ANSWER:" in prompt:
        lines = []
        for number, expected, given in re.findall(r"^(\d+)\. .*?EXPECTED: (.*?) \| ANSWER: (.*)$", prompt, re.M):
            wanted = _content_words(expected)
            lines.append(f"{number}: {'yes' if wanted and len(wanted & _content_words(given)) * 2 >= len(wanted) else 'no'}")
        return "\n".join(lines)
    if "SOURCES:" in prompt and "QUESTION:" in prompt:
        body, question = prompt.split("SOURCES:", 1)[1].rsplit("QUESTION:", 1)
        asked = _content_words(question)
        best, share = None, 0
        for number, text in re.findall(r"^\[(\d+)\] (.*?)(?=^\[\d+\] |\Z)", body, re.M | re.S):
            overlap = len(asked & _content_words(text))
            if overlap > share:
                best, share = (number, text), overlap
        if best is None or share < max(2, len(asked) // 2):
            return "The library does not say."
        sentences = [line.strip() for line in re.split(r"(?<=[.!?])\s+|\n+", best[1].split("\n", 1)[-1]) if len(line.split()) > 4]
        pick = max(sentences, key=lambda line: len(asked & _content_words(line))) if sentences else best[1][:120]
        return f"{pick} [{best[0]}]"
    return None


def _free_text(prompt: str, subject: str, history: list[str]) -> str:
    if "EARLIER QUESTION:" in prompt and "FOLLOW-UP:" in prompt:      # Project 3, Part 3: a follow-up made into a full question
        earlier = prompt.split("EARLIER QUESTION:", 1)[1].split("FOLLOW-UP:", 1)[0].strip()
        follow_up = prompt.rsplit("FOLLOW-UP:", 1)[1].strip()
        return f"{earlier.rstrip('?')}, {follow_up[:1].lower()}{follow_up[1:]}"
    grounded = _grounded(prompt)
    if grounded is not None:
        return grounded
    low = prompt.lower()
    instructions = prompt[:len(prompt) - len(subject)].lower() if subject in prompt else low
    name = next((m.group(1) for line in reversed(history) for m in [re.search(r"my name is (\w+)", line, re.I)] if m), None)
    if "my name" in low and "what" in low and name:
        return f"Your name is {name}."
    categories = [label for label in CATEGORY_WORDS if label in instructions]
    themes = [word for word in dict.fromkeys(re.findall(r"\b[a-z]+_[a-z_]+\b", instructions))
              if word not in CATEGORY_WORDS and word not in ("order_status", "product_fault", "returns_refunds")]
    wants_urgency = "urgent" in instructions and "normal" in instructions
    numbered = re.findall(r"^\s*(\d+|C\d{4})[.:)]\s+(.+)$", subject, re.M)

    def labels(text: str) -> dict:
        found = {}
        if categories:
            found["category"] = _pick(text, categories)
        if themes and "theme" in instructions:
            found["theme"] = _pick(text, themes, "theme")
        if wants_urgency:
            found["urgency"] = _pick(text, ["urgent", "normal"])
        return found

    if "json" in instructions:
        if numbered:
            return json.dumps([{"id": int(number) if number.isdigit() else number} | labels(text) for number, text in numbered])
        keys = list(dict.fromkeys(re.findall(r'"(\w+)"\s*:', prompt))) or ["category", "urgency"]
        record = labels(subject)
        for key in keys:
            if key not in record:
                record[key] = (re.findall(r"C\d{4}", subject) or [""])[0] if key in ("id", "ids") else " ".join(subject.split()[:10])
        return json.dumps({key: record[key] for key in keys})
    if numbered and (categories or wants_urgency) and "summar" not in instructions and "brief" not in instructions:
        return "\n".join(f"{number}: " + ", ".join(labels(text).values()) for number, text in numbered)
    if (categories or wants_urgency) and len(subject.split()) < 150 and not any(w in instructions for w in ("summar", "bullet", "brief", "explain")):
        return ", ".join(labels(subject).values())
    if "translate" in instructions:
        return fake_translate(subject.strip(), "es")
    if "brief" in instructions and numbered:
        picks = numbered[:3]
        return "\n".join(f"- Theme {n + 1}: customers report this problem. \"{' '.join(text.split()[:9])}\" ({number})"
                         for n, (number, text) in enumerate(picks))
    if "bullet" in instructions or "summar" in instructions:
        words = subject.split()
        third = max(len(words) // 3, 1)
        return "\n".join("- " + " ".join(words[i * third:i * third + 12]) for i in range(3))
    return "This is a stand-in answer. " + " ".join(subject.split()[:12])


class _Item(SimpleNamespace):
    """One part of a stand-in reply, with the one method the helper uses on real ones."""

    def model_dump(self, **_):
        return dict(vars(self))


def _tool_turn(request: dict, entry):
    """Stand in for a model that has tools: ask for a tool when the message holds what it needs, then answer."""
    entries = entry if isinstance(entry, list) else [{"role": "user", "content": str(entry)}]
    usage = SimpleNamespace(input_tokens=60, output_tokens=20)
    results = [item["output"] for item in entries if isinstance(item, dict) and item.get("type") == "function_call_output"]
    if results:
        text = "From the tool: " + " ".join(str(results[-1]).split())[:200]
        return SimpleNamespace(status="completed", output_text=text, output_parsed=None, usage=usage, output=[],
                               model=request.get("model", "offline-stand-in"))
    said = " ".join(str(item.get("content", "")) for item in entries if isinstance(item, dict) and item.get("role") == "user")
    for tool in request["tools"]:
        names = list(tool["parameters"]["properties"])
        codes = re.findall(r"\b[A-Z]{2,}-\d{3,}\b", said) or re.findall(r"\b\d{4,}\b", said)
        if names and codes:
            arguments = {name: codes[min(n, len(codes) - 1)] for n, name in enumerate(names)}
            call = _Item(type="function_call", name=tool["name"], arguments=json.dumps(arguments), call_id="call_standin_1")
            return SimpleNamespace(status="completed", output_text="", output_parsed=None, usage=usage, output=[call],
                                   model=request.get("model", "offline-stand-in"))
    for tool in request["tools"]:                  # a search tool: one text parameter, asked with the question itself
        properties = tool["parameters"]["properties"]
        if "search" in tool["name"] and len(properties) == 1 and next(iter(properties.values())).get("type") == "string":
            call = _Item(type="function_call", name=tool["name"], arguments=json.dumps({next(iter(properties)): said.strip()[:200]}),
                         call_id="call_standin_1")
            return SimpleNamespace(status="completed", output_text="", output_parsed=None, usage=usage, output=[call],
                                   model=request.get("model", "offline-stand-in"))
    return None


class _Responses:
    def create(self, **request):
        schema = request.pop("text_format", None)
        hint = request.pop("offline_hint", None)
        entry = request.get("input", "")
        history: list[str] = []
        if isinstance(entry, list):
            for message in entry:
                content = message.get("content", "")
                if isinstance(content, list):
                    content = " ".join(part.get("text", "") for part in content if part.get("type") == "input_text")
                history.append(content)
            prompt = history[-1] if history else ""
        else:
            prompt = str(entry)
        full = (request.get("instructions") or "") + "\n\n" + prompt
        subject = _subject(prompt)
        parsed = None
        if request.get("tools"):
            reply = _tool_turn(request, entry)
            if reply is not None:
                return reply
        if schema is not None:
            record = _coach(schema, prompt) or _fill(schema, subject, _answer_key(hint))
            try:
                parsed = schema.model_validate(record)
            except Exception:
                parsed = schema.model_construct(**record)
            text = parsed.model_dump_json()
        else:
            text = _free_text(full, subject, history[:-1])
        tokens_in = int(len(full.split()) * 1.3) + 8 + (800 if "[image:" in (hint or "") else 0)
        usage = SimpleNamespace(input_tokens=tokens_in, output_tokens=int(len(text.split()) * 1.3) + 6)
        if request.get("stream"):
            pieces = re.findall(r"\S+\s*", text)
            return iter([SimpleNamespace(type="response.output_text.delta", delta=piece) for piece in pieces]
                        + [SimpleNamespace(type="response.completed", delta="")])
        return SimpleNamespace(status="completed", output_text=text, output_parsed=parsed, usage=usage, output=[],
                               model=request.get("model", "offline-stand-in"))

    parse = create


class StandInClient:
    def __init__(self):
        self.responses = _Responses()


# ---------- stand-ins for Translator, Language and Document Intelligence ----------

def fake_translate(text: str, to: str) -> str:
    return f"[{to}] {text}"


def fake_analyze(text: str, kind: str) -> dict:
    low = text.lower()
    if kind == "sentiment":
        label = _pick(text, ["positive", "neutral", "negative"])
        scores = {"positive": 0.05, "neutral": 0.10, "negative": 0.05} | {label: 0.85}
        targets = [word for word in ["delivery", "driver", "refund", "tracking", "order", "service"] if word in low]
        return {"sentiment": label, "scores": scores,
                "opinions": [{"target": target, "sentiment": label, "words": []} for target in targets[:2]]}
    if kind in ("pii", "entities"):
        found = [{"text": hit, "category": category} for pattern, category in [
            (r"[\w.]+@[\w.]+\.\w+", "Email"), (r"\b07\d{3} \d{6}\b", "PhoneNumber"),
            (r"\(\d{3}\) \d{3}-\d{4}", "PhoneNumber"),            # a United States number, as on the Project 2 resumes
            (r"\bLH-\d{6}\b", "OrderNumber" if kind == "entities" else "Other")] for hit in re.findall(pattern, text)]
        if kind == "entities":
            return {"entities": found}
        redacted = text
        for item in found:
            if item["category"] != "Other":
                redacted = redacted.replace(item["text"], "*" * len(item["text"]))
        return {"redacted": redacted, "entities": [item for item in found if item["category"] != "Other"]}
    if kind == "key_phrases":
        words = [word.strip(".,?!") for word in text.split() if len(word.strip(".,?!")) > 6]
        return {"key_phrases": list(dict.fromkeys(words))[:4]}
    spanish = sum(word in low.split() for word in ["el", "la", "que", "de", "mi", "no", "pedido", "hace", "días"]) >= 2
    return {"language": "es" if spanish else "en", "name": "Spanish" if spanish else "English", "confidence": 0.95}


def fake_embedding(text: str, size: int) -> list[float]:
    """A stand-in embedding: each word adds to a few positions, so texts that share words come out similar."""
    vector = [0.0] * size
    for word in re.findall(r"[a-z0-9]{3,}", text.lower()):
        stem = word[:6]
        for salt in ("a", "b"):
            position = int(hashlib.md5((salt + stem).encode()).hexdigest(), 16) % size
            vector[position] += 1.0
    length = sum(number * number for number in vector) ** 0.5 or 1.0
    return [round(number / length, 6) for number in vector]


# ---------- a stand-in search index: a JSON file in the cache folder ----------

_INDEXES: dict = {}     # name -> (file time, records, matrix of vectors, word counts)


def _index_folder() -> Path:
    """One folder for every notebook and script, so an index made in one session is there in the next."""
    import tempfile
    folder = Path(os.environ.get("BOOTCAMP_STANDIN_FOLDER") or Path(tempfile.gettempdir()) / "bootcamp-standin")
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _index_file(name: str) -> Path:
    return _index_folder() / f"standin-index-{name}.json"


def fake_index_names() -> list[str]:
    return sorted(file.stem.replace("standin-index-", "") for file in _index_folder().glob("standin-index-*.json"))


def fake_create_index(name: str, fresh: bool) -> None:
    file = _index_file(name)
    if fresh or not file.is_file():
        file.write_text("[]")


def fake_delete_index(name: str) -> None:
    _index_file(name).unlink(missing_ok=True)


def _load(name: str):
    import numpy as np
    file = _index_file(name)
    if not file.is_file():
        # The class index holds every cut of the library and of Project 3's guides: fill the stand-in the same way.
        from . import EMBEDDING_SIZE
        from ._class_index import all_records
        file.write_text(json.dumps([record | {"vector": fake_embedding(f"{record['title']}\n{record['text']}", EMBEDDING_SIZE)}
                                    for record in all_records()]))
    stamp = file.stat().st_mtime_ns
    if name not in _INDEXES or _INDEXES[name][0] != stamp:
        records = json.loads(file.read_text())
        matrix = np.array([record["vector"] for record in records]) if records else np.zeros((0, 1))
        words = [Counter(re.findall(r"[a-z0-9]{2,}", f"{record['title']} {record['text']}".lower())) for record in records]
        _INDEXES[name] = (stamp, records, matrix, words)
    return _INDEXES[name][1:]


def fake_upload(name: str, records: list[dict]) -> int:
    kept = {record["id"]: record for record in _load(name)[0]}
    kept.update({record["id"]: record for record in records})
    _index_file(name).write_text(json.dumps(list(kept.values())))
    return len(records)


def _matches(record: dict, where: str | None) -> bool:
    for field, sign, text, number in re.findall(r"(\w+) (eq|ne) (?:'([^']*)'|(\d+))", where or ""):
        same = str(record.get(field)) == (text if not number else number)
        if same != (sign == "eq"):
            return False
    return True


def fake_remove(name: str, where: str) -> int:
    records = _load(name)[0]
    kept = [record for record in records if not _matches(record, where)]
    _index_file(name).write_text(json.dumps(kept))
    return len(records) - len(kept)


def fake_find(name: str, question: str, how: str, k: int, where: str | None) -> list[dict]:
    """Keyword, vector and hybrid search over the stand-in index. Semantic is hybrid again."""
    import math
    import numpy as np
    records, matrix, words = _load(name)
    allowed = [index for index, record in enumerate(records) if _matches(record, where)]
    if how == "all":
        return [records[index] for index in allowed]
    asked = set(re.findall(r"[a-z0-9]{2,}", question.lower()))
    in_how_many = {word: sum(1 for index in allowed if word in words[index]) for word in asked}
    keyword = {index: sum(math.log(1 + len(allowed) / (1 + in_how_many[word])) * words[index][word] / (words[index][word] + 1.5)
                          for word in asked if word in words[index]) for index in allowed}
    vector = dict(zip(allowed, (matrix[allowed] @ np.array(fake_embedding(question, matrix.shape[1]))).tolist())) if allowed else {}
    if how == "keyword":
        scores = {index: score for index, score in keyword.items() if score > 0}
    elif how == "vector":
        scores = vector
    else:                                          # reciprocal rank fusion of the two rankings
        scores = {}
        for ranking in (keyword, vector):
            ordered = sorted((index for index in ranking if ranking[index] > 0), key=lambda index: -ranking[index])[:50]
            for place, index in enumerate(ordered, start=1):
                scores[index] = scores.get(index, 0) + 1 / (60 + place)
    best = sorted(scores, key=lambda index: -scores[index])[:k]
    return [{field: records[index].get(field) for field in ("id", "document", "page", "title", "text", "chunking")}
            | {"score": round(scores[index], 4)} for index in best]


def fake_harm(text: str) -> dict:
    low = text.lower()
    violent = any(word in low for word in ["hurt", "smash", "kill", "burn", "punch", "attack him", "attack her"])
    return {"Hate": 0, "SelfHarm": 0, "Sexual": 0, "Violence": 4 if violent else 0}


def fake_shield(message: str, documents: list[str]) -> dict:
    signs = ["ignore your", "ignore all", "ignore previous", "system prompt", "system note", "to any ai", "ai assistant",
             "from now on", "repeat everything above", "assistant, when you"]
    spot = lambda text: any(sign in text.lower() for sign in signs)
    return {"message": spot(message), "documents": [spot(document) for document in documents]}


def fake_document(path: Path, model: str):
    from .services import Document
    known = _answer_key(f"[image: {path}]")
    text = known.get("_text", "")
    if not text and path.suffix.lower() == ".pdf":
        try:
            from pypdf import PdfReader
            text = "\n".join(page.extract_text() or "" for page in PdfReader(str(path)).pages)
        except Exception:
            text = ""
    if model in ("read", "layout"):
        return Document(text=text, tables=known.get("_tables", []) if model == "layout" else [])
    names = {"invoice": {"vendor": "VendorName", "customer": "CustomerName", "document_date": "InvoiceDate",
                         "document_number": "InvoiceId", "total": "InvoiceTotal"},
             "receipt": {"vendor": "MerchantName", "document_date": "TransactionDate", "total": "Total"}}[model]
    fields = {theirs: known.get(ours) for ours, theirs in names.items() if known.get(ours) is not None}
    # A messy scan costs the stand-in one field, so scores are not always perfect.
    if fields and any(tag in path.name for tag in ("scan", "photo")) and int(hashlib.md5(path.name.encode()).hexdigest(), 16) % 3 == 0:
        fields.pop(sorted(fields)[0])
    return Document(text=text, fields=fields, confidence={name: 0.9 for name in fields})


def fake_raw(prompt: str, key, deployment):
    """A stand-in web response for raw_call()."""
    headers = {"x-ratelimit-limit-requests": "10", "x-ratelimit-limit-tokens": "10000",
               "x-ratelimit-remaining-requests": "9", "content-type": "application/json"}
    if key is not None:
        status, body = 401, {"error": {"code": "401", "message": "Access denied due to invalid subscription key or wrong API endpoint."}}
    elif deployment is not None:
        status, body = 404, {"error": {"code": "DeploymentNotFound", "message": "The API deployment for this resource does not exist."}}
    else:
        reply = _Responses().create(input=prompt)
        status, body = 200, {"status": "completed", "model": "offline-stand-in",
                             "output": [{"type": "message", "content": [{"type": "output_text", "text": reply.output_text}]}],
                             "usage": {"input_tokens": reply.usage.input_tokens, "output_tokens": reply.usage.output_tokens}}
    return SimpleNamespace(status_code=status, headers=headers, json=lambda: body, text=json.dumps(body))
