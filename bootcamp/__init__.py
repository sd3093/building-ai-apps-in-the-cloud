"""bootcamp: the one import every lesson uses.

    from bootcamp import ask
    print(ask("In one sentence, what is cloud computing?"))

To check your connection, run this in the terminal:

    python -m bootcamp

You do not need to read this file. Session 3 builds, in the notebook, the same web request that ask() sends;
the rest of this file adds conveniences around that request: waiting when the model is busy, plain-English errors,
a cache, and the cost of each call.
"""
from __future__ import annotations

import base64
import hashlib
import json
import mimetypes
import os
import time
import typing
from dataclasses import asdict, dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

# US dollars per one million tokens (input, output), from each model's pricing page.
# If you deploy a model that is not listed, add a line for it.
PRICES = {
    "gpt-5-mini": (0.25, 2.00),
    "gpt-5.4-mini": (0.75, 4.50),
}
DEFAULT_PRICE = "gpt-5-mini"   # rates used for a model that is not in PRICES

REQUIRED = ["AZURE_OPENAI_ENDPOINT", "AZURE_OPENAI_API_KEY", "AZURE_OPENAI_CHAT_DEPLOYMENT"]

REPO = Path(__file__).resolve().parents[1]      # the top folder of the course
LIBRARY = REPO / "data" / "handbook"            # the document library for Sessions 15 to 18
EMBEDDING_SIZE = 512       # how many numbers describe each text


def price_known(model: str) -> bool:
    """True if PRICES has rates for this model name."""
    return any(model.startswith(name) for name in PRICES)


def price_for(model: str) -> tuple[float, float]:
    """Dollars per million tokens (input, output) for a name such as gpt-5-mini-2025-08-07."""
    matches = [name for name in PRICES if model.startswith(name)]
    return PRICES[max(matches, key=len)] if matches else PRICES[DEFAULT_PRICE]


@dataclass
class Answer:
    """What comes back from one call: the text, plus what the call used."""

    text: str
    input_tokens: int
    output_tokens: int
    model: str
    seconds: float
    data: object = None          # the filled-in schema, when you asked with schema=
    cached: bool = False         # True when the answer came from the cache, at no cost
    calls: list = field(default_factory=list)   # the tools the model asked for, when you passed tools=

    @property
    def cost(self) -> float:
        """Price of this call in US dollars (zero when it came from the cache)."""
        if self.cached:
            return 0.0
        price_in, price_out = price_for(self.model)
        return (self.input_tokens * price_in + self.output_tokens * price_out) / 1_000_000

    def __str__(self) -> str:
        return self.text


def _offline() -> bool:
    return os.environ.get("BOOTCAMP_OFFLINE") == "1"


def find_env_file(start: str | Path | None = None) -> Path | None:
    """Look for a .env file here, then in each folder above, then at the top of the course folder."""
    folder = Path(start or Path.cwd()).resolve()
    for candidate in [folder, *folder.parents, REPO]:
        if (candidate / ".env").is_file():
            return candidate / ".env"
    return None


def settings() -> dict:
    """Connection settings: Codespaces secrets, if you have any, then the .env file that
    `python -m bootcamp setup` writes on top. The file wins because it is the newer of the two: an editor
    may copy the file's values into a running terminal or notebook, and those copies go stale when you
    run setup again."""
    values: dict = {name: value for name, value in os.environ.items() if name.startswith("AZURE_")}
    env_file = find_env_file()
    if env_file:
        from dotenv import dotenv_values
        values.update({name: value for name, value in dotenv_values(env_file).items() if value})
    # Pasted values often carry a stray space, line break or pair of quotes.
    values = {name: value.strip().strip("\"'") for name, value in values.items() if value and value.strip()}
    missing = [name for name in REQUIRED if not values.get(name)]
    if missing and not _offline():
        raise RuntimeError(
            "Missing settings: " + ", ".join(missing) + ". In the terminal, run:  python -m bootcamp setup  "
            "and paste the settings line from your instructor.")
    return values


def base_url(endpoint: str) -> str:
    """The address the OpenAI client needs, from any form of the Azure endpoint."""
    if "://" not in endpoint:
        endpoint = "https://" + endpoint
    parts = urlsplit(endpoint)
    return f"{parts.scheme}://{parts.netloc}/openai/v1/"


_client = None
_client_for = None      # the endpoint and key the connection was made with


def client():
    """One connection to the model service, created the first time it is needed, and made again
    when your settings change, so new settings work without restarting anything."""
    global _client, _client_for
    if _offline():
        if _client is None:
            from ._standin import StandInClient
            _client = StandInClient()
        return _client
    found = settings()
    wanted = (found["AZURE_OPENAI_ENDPOINT"], found["AZURE_OPENAI_API_KEY"])
    if _client is None or _client_for != wanted:
        from openai import OpenAI
        _client = OpenAI(
            base_url=base_url(wanted[0]),
            api_key=wanted[1],
            timeout=120,       # seconds to wait for one answer
            max_retries=0,     # waiting and retrying is done in _create(), where you can see it
        )
        _client_for = wanted
    return _client


def deployment_name() -> str:
    """The name of the model deployment that answers by default."""
    if _offline():
        return "offline-stand-in"
    return settings()["AZURE_OPENAI_CHAT_DEPLOYMENT"]


def other_deployment() -> str | None:
    """The name of your second model deployment, or None if you have not set one.
    It comes from the setting AZURE_OPENAI_CHAT_DEPLOYMENT_LARGE."""
    if _offline():
        return "offline-larger-stand-in"
    return settings().get("AZURE_OPENAI_CHAT_DEPLOYMENT_LARGE")


def _explain(error: Exception, model: str) -> str | None:
    """One plain sentence for the failures learners meet most; None for anything else."""
    import openai
    if isinstance(error, openai.AuthenticationError):
        return "Azure rejected the key (error 401). Check AZURE_OPENAI_API_KEY."
    if isinstance(error, openai.NotFoundError):
        return (f"Azure found no deployment named '{model}' at this endpoint (error 404). "
                "Check AZURE_OPENAI_CHAT_DEPLOYMENT and AZURE_OPENAI_ENDPOINT.")
    if _is_rate_limit(error):
        return "The model is at its limit of requests per minute (error 429). Wait a minute, then run the cell again."
    if isinstance(error, openai.BadRequestError):
        detail = f"{getattr(error, 'code', '')} {getattr(error, 'body', '')} {error}"
        if "content_filter" in detail or "content management" in detail:
            return f"Azure's content filter blocked this request (error 400){_filter_reason(error)}. Change the text and run it again."
    if isinstance(error, openai.APITimeoutError):
        return "Azure took too long to answer. Run the cell again."
    if isinstance(error, openai.APIConnectionError):
        return "Could not reach Azure. Check AZURE_OPENAI_ENDPOINT and your internet connection."
    return None


FILTER_NAMES = {"sexual": "sexual content", "violence": "violence", "hate": "hate", "self_harm": "self-harm",
                "jailbreak": "an attempt to override the instructions", "indirect_attack": "instructions hidden in a document"}


def _filter_reason(error: Exception) -> str:
    """What the content filter took the text for, when the error says. Empty when it does not."""
    try:
        body = error.body if isinstance(getattr(error, "body", None), dict) else {}
        results = [entry.get("content_filter_results") or {} for entry in body.get("content_filters") or []]
        results.append((body.get("innererror") or {}).get("content_filter_result") or {})
        found = [FILTER_NAMES.get(name, name.replace("_", " ")) for result in results
                 for name, verdict in result.items() if isinstance(verdict, dict) and verdict.get("filtered")]
    except Exception:
        found = []
    return ": it read the text as " + " and ".join(dict.fromkeys(found)) if found else ""


RATE_LIMIT_PAUSE = 20      # seconds to wait when Azure reports the limit without saying how long to wait
RATE_LIMIT_STEP = 5        # each further wait at the limit lasts at least this many seconds longer


def _is_rate_limit(error: Exception) -> bool:
    """True for a 429, and for the same refusal when it arrives part-way through a streamed answer."""
    import openai
    if isinstance(error, openai.RateLimitError):
        return True
    if not isinstance(error, openai.APIError):
        return False
    detail = f"{getattr(error, 'code', '')} {getattr(error, 'body', '')} {error}".lower()
    return "rate limit" in detail or "rate_limit" in detail or "too many requests" in detail


def _wait_for_limit(error: Exception, attempt: int, what: str = "The model is at its limit of requests per minute") -> None:
    """Sleep for as long as Azure asks, or a sensible time when it does not say."""
    headers = getattr(getattr(error, "response", None), "headers", {}) or {}
    if "retry-after-ms" in headers:
        pause = float(headers["retry-after-ms"]) / 1000
    elif "retry-after" in headers:
        pause = float(headers["retry-after"])
    else:
        pause = RATE_LIMIT_PAUSE if _is_rate_limit(error) else 2 ** attempt
    if _is_rate_limit(error):
        pause = max(pause, RATE_LIMIT_STEP * attempt)   # a limit on tokens a minute can take a while to free up: wait longer each time
    pause = min(pause, 65)
    if _is_rate_limit(error) and pause >= 5:          # a wait of a few seconds is not worth a message
        print(f"{what}. Waiting {pause:.0f} seconds, then trying again.")
    elif not _is_rate_limit(error) and pause >= 4:
        print(f"No answer from Azure yet. Trying again in {pause:.0f} seconds.")
    time.sleep(pause)


def _create(request: dict, schema=None, hint: str | None = None):
    """Make the call. If the model is at its requests-per-minute limit, say so, wait, and try again."""
    import openai
    connection = client()
    for attempt in range(1, 11):
        try:
            if _offline():
                return connection.responses.create(**request, text_format=schema, offline_hint=hint)
            if schema is not None:
                return connection.responses.parse(**request, text_format=schema)
            return connection.responses.create(**request)
        except openai.APIError as error:
            may_pass = isinstance(error, (openai.APIConnectionError, openai.InternalServerError)) or _is_rate_limit(error)
            if not may_pass or attempt == 10:
                raise
            _wait_for_limit(error, attempt)


# ---------- the cache: an answer you already paid for is kept in a small file ----------

def cache_folder() -> Path:
    """Where cached answers live: a .cache folder beside the .env file, or in this folder."""
    env_file = find_env_file()
    folder = (env_file.parent if env_file else Path.cwd()) / ".cache"
    folder.mkdir(exist_ok=True)
    return folder


def _schema_recipe(schema):
    """A schema's name and its fields, so that an answer is asked for again when the fields change."""
    if schema is None:
        return None
    try:
        return [schema.__name__, schema.model_json_schema()]
    except Exception:
        return getattr(schema, "__name__", str(schema))


def _cache_file(request: dict, schema) -> Path:
    recipe = json.dumps([request, _schema_recipe(schema)], sort_keys=True, default=str)
    return cache_folder() / (hashlib.sha256(recipe.encode()).hexdigest()[:24] + ".json")


def _image_part(image) -> dict:
    """An image as the model expects it: a web address, or the file's bytes written as text."""
    if isinstance(image, str) and image.startswith(("http://", "https://")):
        return {"type": "input_image", "image_url": image}
    path = Path(image)
    kind = mimetypes.guess_type(path.name)[0] or "image/png"
    encoded = base64.b64encode(path.read_bytes()).decode()
    return {"type": "input_image", "image_url": f"data:{kind};base64,{encoded}"}


def _send(request: dict, schema=None, cache: bool = False, hint: str | None = None) -> Answer:
    """Send one request, explain the common failures, and return an Answer."""
    started = time.perf_counter()
    file = _cache_file(request, schema) if cache else None
    if file and file.is_file():
        try:
            saved = json.loads(file.read_text())
            saved["data"] = schema.model_validate(saved["data"]) if schema and saved["data"] else None
            return Answer(**{**saved, "cached": True, "seconds": time.perf_counter() - started})
        except Exception:
            pass                                      # a kept answer that cannot be read is asked for again
    try:
        response = _create(request, schema, hint)
    except Exception as error:
        reason = _explain(error, request["model"])
        if reason is None:
            raise
        raise RuntimeError(reason) from None
    seconds = time.perf_counter() - started
    if response.status != "completed" or not response.output_text.strip():
        why = getattr(getattr(response, "incomplete_details", None), "reason", None)
        raise RuntimeError(
            f"The model did not finish its answer (status: {response.status}"
            + (f", reason: {why}" if why else "")
            + "). Raise max_output_tokens or shorten the prompt.")
    answer = Answer(
        text=response.output_text.strip(),
        input_tokens=response.usage.input_tokens,
        output_tokens=response.usage.output_tokens,
        model=getattr(response, "model", None) or request["model"],
        seconds=seconds,
        data=getattr(response, "output_parsed", None) if schema is not None else None,
    )
    if file:
        saved = asdict(answer) | {"data": answer.data.model_dump() if answer.data is not None else None}
        file.write_text(json.dumps(saved))
    return answer


# ---------- tools: the model asks, your code acts ----------

def tool_description(function) -> dict:
    """What the model is told about one of your functions: its name, its docstring and its parameters."""
    import inspect
    kinds = {str: "string", int: "integer", float: "number", bool: "boolean"}
    properties = {name: {"type": kinds.get(parameter.annotation, "string")}
                  for name, parameter in inspect.signature(function).parameters.items()}
    return {"type": "function", "name": function.__name__,
            "description": " ".join((function.__doc__ or function.__name__).split()),
            "parameters": {"type": "object", "properties": properties, "required": list(properties),
                           "additionalProperties": False},
            "strict": True}


def _send_with_tools(request: dict, tools: list, hint: str | None = None, rounds: int = 5) -> Answer:
    """Let the model ask for tools. Each time it asks, run the function and send the result back."""
    functions = {function.__name__: function for function in tools}
    entries = request["input"] if isinstance(request["input"], list) else [{"role": "user", "content": request["input"]}]
    request = request | {"input": list(entries), "tools": [tool_description(function) for function in tools],
                         "include": ["reasoning.encrypted_content"]}   # lets the model's own notes travel with the request
    started, calls, tokens_in, tokens_out = time.perf_counter(), [], 0, 0
    for _ in range(rounds):
        try:
            response = _create(request, hint=hint)
        except Exception as error:
            reason = _explain(error, request["model"])
            if reason is None:
                raise
            raise RuntimeError(reason) from None
        tokens_in += response.usage.input_tokens
        tokens_out += response.usage.output_tokens
        wanted = [item for item in response.output if item.type == "function_call"]
        if not wanted:
            break
        request["input"] += [item.model_dump(exclude_none=True) for item in response.output]   # the model's turn, kept as sent
        for item in wanted:
            arguments = json.loads(item.arguments or "{}")
            try:
                result = functions[item.name](**arguments)
            except Exception as error:     # the model is told the tool failed, and can say so
                result = f"The tool failed: {error}"
            calls.append({"tool": item.name, "arguments": arguments, "result": result})
            request["input"].append({"type": "function_call_output", "call_id": item.call_id,
                                     "output": result if isinstance(result, str) else json.dumps(result, default=str)})
    if not response.output_text.strip():
        raise RuntimeError("The model kept asking for tools and never answered. Check what your tool returns.")
    return Answer(text=response.output_text.strip(), input_tokens=tokens_in, output_tokens=tokens_out,
                  model=getattr(response, "model", None) or request["model"],
                  seconds=time.perf_counter() - started, calls=calls)


def ask(prompt: str, instructions: str | None = None, model: str | None = None,
        max_output_tokens: int = 2000, image=None, schema=None, cache: bool = False,
        effort: str = "low", tools: list | None = None) -> Answer:
    """Send one prompt to the course model and return its Answer.

    image   a file path or web address of a picture for the model to look at
    schema  a class that lists the fields you want back; the result is in answer.data.
            list[MyClass] asks for a list of such records: answer.data is then a list
    cache   True keeps the answer in a file, so asking again is instant and free
    effort  how hard the model thinks before answering: "minimal", "low", "medium" or "high"
    tools   Python functions the model may ask your code to run; what it asked for is in answer.calls
    """
    content = prompt if image is None else [
        {"role": "user", "content": [{"type": "input_text", "text": prompt}, _image_part(image)]}]
    request = {
        "model": model or deployment_name(),
        "input": content,
        "reasoning": {"effort": effort},
        "max_output_tokens": max_output_tokens,
        "store": False,
    }
    if instructions:
        request["instructions"] = instructions
    hint = prompt if image is None else f"{prompt}\n[image: {image}]"
    if tools:
        return _send_with_tools(request, tools, hint)
    if typing.get_origin(schema) is list:
        # A list of records, such as schema=list[Label]. The service wants one object back, so the list
        # travels inside a small wrapper, and answer.data is the plain list again.
        wrapper = _list_wrapper(typing.get_args(schema)[0])
        answer = _send(request, schema=wrapper, cache=cache, hint=hint)
        answer.data = list(answer.data.items) if answer.data is not None else []
        return answer
    return _send(request, schema=schema, cache=cache, hint=hint)


_wrappers: dict = {}


def _list_wrapper(item):
    """A schema with one field, `items`, holding a list of `item` records."""
    if item not in _wrappers:
        from pydantic import create_model
        _wrappers[item] = create_model(f"ListOf{item.__name__}", items=(list[item], ...))
    return _wrappers[item]


def chat(messages: list[dict], instructions: str | None = None, model: str | None = None,
         max_output_tokens: int = 2000, effort: str = "low", tools: list | None = None) -> Answer:
    """Continue a conversation. messages is the whole history so far:
    [{"role": "user", "content": "..."}, {"role": "assistant", "content": "..."}, ...]

    tools   Python functions the model may ask your code to run; what it asked for is in answer.calls"""
    request = {
        "model": model or deployment_name(),
        "input": [{"role": message["role"], "content": message["content"]} for message in messages],
        "reasoning": {"effort": effort},
        "max_output_tokens": max_output_tokens,
        "store": False,
    }
    if instructions:
        request["instructions"] = instructions
    hint = messages[-1]["content"] if messages else ""
    if tools:
        return _send_with_tools(request, tools, hint)
    return _send(request, hint=hint)


def stream(messages: list[dict] | str, instructions: str | None = None, model: str | None = None,
           max_output_tokens: int = 2000, effort: str = "low"):
    """Like chat(), but hands back the answer piece by piece as the model writes it.

        for piece in stream("Tell me a short story"):
            print(piece, end="")
    """
    if isinstance(messages, str):
        messages = [{"role": "user", "content": messages}]
    request = {
        "model": model or deployment_name(),
        "input": [{"role": message["role"], "content": message["content"]} for message in messages],
        "reasoning": {"effort": effort},
        "max_output_tokens": max_output_tokens,
        "store": False,
        "stream": True,
    }
    if instructions:
        request["instructions"] = instructions
    for attempt in range(1, 7):
        started = False
        try:
            for event in _create(request):
                if event.type == "response.output_text.delta":
                    started = True
                    yield event.delta
            return
        except Exception as error:
            # With streaming, Azure can accept the request and then report the limit inside the stream.
            # If nothing has been shown yet, it is safe to wait and ask again.
            import openai
            inside_stream = _is_rate_limit(error) and not isinstance(error, openai.RateLimitError)
            if inside_stream and not started and attempt < 6:
                _wait_for_limit(error, attempt)
                continue
            reason = _explain(error, request["model"])
            if reason is None:
                raise
            raise RuntimeError(reason) from None


# ---------- embeddings: a text as a list of numbers that places its meaning ----------

def embedding_deployment() -> str:
    """The name of the embedding deployment: AZURE_OPENAI_EMBEDDING_DEPLOYMENT, or the course default."""
    return settings().get("AZURE_OPENAI_EMBEDDING_DEPLOYMENT") or "text-embedding-3-small"


def embed(texts: list[str] | str, cache: bool = True) -> list[list[float]]:
    """Turn each text into a list of 512 numbers. Texts with similar meanings get similar numbers.

    One list comes back for each text, in the same order. Each list has length 1, so the
    similarity of two texts is the sum of their numbers multiplied pair by pair (the dot product).
    Results are kept in the cache, so a text is only ever sent once.
    """
    if isinstance(texts, str):
        texts = [texts]
    model = "offline-stand-in" if _offline() else embedding_deployment()
    files = [cache_folder() / ("e-" + hashlib.sha256(f"{model}|{EMBEDDING_SIZE}|{text}".encode()).hexdigest()[:24] + ".json")
             for text in texts]
    vectors: list = [json.loads(file.read_text()) if cache and file.is_file() else None for file in files]
    missing = [index for index, vector in enumerate(vectors) if vector is None]
    for batch in _embedding_batches(texts, missing):
        fresh = _embed_batch([texts[index] for index in batch], model)
        for index, vector in zip(batch, fresh):
            vectors[index] = vector
            if cache:
                files[index].write_text(json.dumps(vector))
    return vectors


def _embedding_batches(texts: list[str], indexes: list[int], most: int = 32, budget: int = 20000):
    """Groups of at most 32 texts and about 5,000 tokens, so one request fits inside a small deployment's limit."""
    batch, size = [], 0
    for index in indexes:
        if batch and (len(batch) >= most or size + len(texts[index]) > budget):
            yield batch
            batch, size = [], 0
        batch.append(index)
        size += len(texts[index])
    if batch:
        yield batch


def _embed_batch(batch: list[str], model: str) -> list[list[float]]:
    if _offline():
        from ._standin import fake_embedding
        return [fake_embedding(text, EMBEDDING_SIZE) for text in batch]
    import openai
    for attempt in range(1, 9):
        try:
            reply = client().embeddings.create(model=model, input=[text or " " for text in batch], dimensions=EMBEDDING_SIZE)
            return [[round(number, 6) for number in item.embedding] for item in reply.data]
        except openai.APIError as error:
            if _is_rate_limit(error) and attempt < 8:
                _wait_for_limit(error, attempt, "The embedding model is at its limit of tokens per minute")
                continue
            reason = _explain(error, model)
            if isinstance(error, openai.NotFoundError):
                reason = (f"Azure found no embedding deployment named '{model}' (error 404). Deploy text-embedding-3-small, "
                          "or set AZURE_OPENAI_EMBEDDING_DEPLOYMENT to the name of yours.")
            if reason is None:
                raise
            raise RuntimeError(reason) from None


def raw_call(prompt: str, key: str | None = None, deployment: str | None = None):
    """The same request ask() makes, sent by hand so you can see every part of it.

    Returns the plain web response: .status_code, .headers and .json().
    Pass a wrong key or deployment name to see what Azure answers.
    """
    if _offline():
        from ._standin import fake_raw
        return fake_raw(prompt, key, deployment)
    import requests
    found = settings()
    return requests.post(
        base_url(found["AZURE_OPENAI_ENDPOINT"]) + "responses",
        headers={"Authorization": "Bearer " + (key or found["AZURE_OPENAI_API_KEY"])},
        json={"model": deployment or found["AZURE_OPENAI_CHAT_DEPLOYMENT"], "input": prompt,
              "reasoning": {"effort": "low"}, "max_output_tokens": 2000, "store": False},
        timeout=120)


def limits() -> dict:
    """How many requests and tokens your deployment allows each minute (costs one tiny call)."""
    reply = raw_call("Reply with the single word: ready")
    return {"requests_per_minute": int(reply.headers.get("x-ratelimit-limit-requests", 0)),
            "tokens_per_minute": int(reply.headers.get("x-ratelimit-limit-tokens", 0))}



# ---------- small helpers that many sessions share ----------

def batches(items, size: int = 10) -> list:
    """Cut a list (or a table) into pieces of `size`, in order: one piece per request."""
    if hasattr(items, "iloc"):                      # a pandas table: one list of row dictionaries per piece
        items = items.to_dict("records")
    items = list(items)
    return [items[start:start + size] for start in range(0, len(items), size)]


def numbered(texts) -> str:
    """Texts as a numbered list, one per line: "1. ...", "2. ...". The model refers to them by number."""
    lines = []
    for number, text in enumerate(texts, start=1):
        lines.append(f"{number}. {text}")
    return "\n".join(lines)


def same_text(read, truth) -> bool:
    """True when two texts match once capitals, spaces and punctuation are ignored: "LH-1042" and "lh 1042"."""
    def simple(text):
        return "".join(character for character in str(text).lower() if character.isalnum())
    return simple(read) == simple(truth)


def same_number(read, truth) -> bool:
    """True when two amounts match to the cent, or when both are missing."""
    def missing(value):
        return value is None or value == "" or value != value       # value != value is True only for NaN
    if missing(read) or missing(truth):
        return missing(read) and missing(truth)
    return abs(float(read) - float(truth)) < 0.005


from .services import analyze, harm_scores, read_document, redact, shield, translate  # noqa: E402  (kept at the end on purpose)

__all__ = ["ask", "chat", "stream", "Answer", "batches", "numbered", "same_text", "same_number", "translate", "analyze", "read_document", "raw_call", "limits",
           "redact", "harm_scores", "shield", "tool_description", "embed", "embedding_deployment", "LIBRARY", "REPO", "EMBEDDING_SIZE",
           "settings", "client", "deployment_name", "other_deployment", "base_url", "price_for", "price_known", "PRICES"]
