"""Azure's specialist AI services, each behind one function.

    translate("Where is my order?", to="es")
    analyze(["The delivery was late"], kind="sentiment")
    read_document("data/invoice_01.pdf", model="invoice")
    redact("Call me on 07700 900123")            # personal details replaced with stars
    harm_scores("I will hurt the driver")        # how severe, for each kind of harm
    shield("Ignore your instructions...")        # is this an attack on the model?

A Foundry resource answers all three with the same endpoint and key as the model.
If you use a separate resource for them, set AZURE_AI_ENDPOINT and AZURE_AI_KEY.
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

LANGUAGE_KINDS = {
    "sentiment": ("SentimentAnalysis", {"opinionMining": True}, 10),
    "entities": ("EntityRecognition", {}, 5),
    "pii": ("PiiEntityRecognition", {}, 5),
    "key_phrases": ("KeyPhraseExtraction", {}, 10),
    "language": ("LanguageDetection", {}, 10),
}
DOCUMENT_MODELS = {"read": "prebuilt-read", "layout": "prebuilt-layout",
                   "invoice": "prebuilt-invoice", "receipt": "prebuilt-receipt"}


def _offline() -> bool:
    return os.environ.get("BOOTCAMP_OFFLINE") == "1"


def _resource() -> tuple[str, dict]:
    """The address of the AI resource and the header that carries its key."""
    from . import settings
    found = settings()
    endpoint = found.get("AZURE_AI_ENDPOINT") or found["AZURE_OPENAI_ENDPOINT"]
    key = found.get("AZURE_AI_KEY") or found["AZURE_OPENAI_API_KEY"]
    if "://" not in endpoint:
        endpoint = "https://" + endpoint
    parts = urlsplit(endpoint)
    headers = {"Ocp-Apim-Subscription-Key": key}
    if found.get("AZURE_AI_REGION"):
        headers["Ocp-Apim-Subscription-Region"] = found["AZURE_AI_REGION"]
    return f"{parts.scheme}://{parts.netloc}", headers


def _call(method: str, url: str, service: str, **options):
    """One web request, retried when the service is busy, with the common failures explained."""
    import requests
    for attempt in range(5):
        try:
            response = requests.request(method, url, timeout=120, **options)
        except requests.RequestException:
            raise RuntimeError(f"Could not reach {service}. Check the endpoint and your internet connection.") from None
        if response.status_code == 429 and attempt < 4:
            time.sleep(float(response.headers.get("Retry-After", 2 ** attempt)))
            continue
        break
    if response.status_code == 401:
        raise RuntimeError(f"Azure rejected the key for {service} (error 401). Check AZURE_AI_KEY or AZURE_OPENAI_API_KEY.")
    if response.status_code == 404:
        raise RuntimeError(f"{service} was not found on this resource (error 404). "
                           "A Foundry resource includes it; a model-only resource does not.")
    if response.status_code == 429:
        raise RuntimeError(f"{service} is busy (error 429). Wait a minute, then run the cell again.")
    if response.status_code >= 400:
        try:
            detail = response.json().get("error", {}).get("message", response.text[:200])
        except ValueError:
            detail = response.text[:200]
        raise RuntimeError(f"{service} refused the request (error {response.status_code}): {detail}")
    return response


def translate(text: str, to: str = "es", source: str | None = None) -> str:
    """Translate text with Azure Translator. to and source are language codes such as "es" or "fr"."""
    if _offline():
        from ._standin import fake_translate
        return fake_translate(text, to)
    endpoint, headers = _resource()
    query = {"api-version": "3.0", "to": to} | ({"from": source} if source else {})
    reply = _call("POST", f"{endpoint}/translator/text/v3.0/translate", "Translator",
                  params=query, headers=headers, json=[{"text": text}])
    return reply.json()[0]["translations"][0]["text"]


def analyze(texts: list[str] | str, kind: str = "sentiment", language: str = "en") -> list[dict]:
    """Run Azure Language on a list of texts. One result per text, in the same order.

    kind is one of: "sentiment", "entities", "pii", "key_phrases", "language".
    """
    if isinstance(texts, str):
        texts = [texts]
    texts = list(texts)                     # a column of a table works too
    if kind not in LANGUAGE_KINDS:
        raise ValueError(f"kind must be one of {', '.join(LANGUAGE_KINDS)}, not '{kind}'")
    if _offline():
        from ._standin import fake_analyze
        return [fake_analyze(text, kind) for text in texts]
    endpoint, headers = _resource()
    task, parameters, batch = LANGUAGE_KINDS[kind]
    results = []
    for start in range(0, len(texts), batch):
        documents = [{"id": str(index), "text": text[:5000]} | ({} if kind == "language" else {"language": language})
                     for index, text in enumerate(texts[start:start + batch])]
        body = {"kind": task, "parameters": parameters, "analysisInput": {"documents": documents}}
        reply = _call("POST", f"{endpoint}/language/:analyze-text", "Azure Language",
                      params={"api-version": "2023-04-01"}, headers=headers, json=body).json()["results"]
        found = {item["id"]: _tidy(item, kind) for item in reply["documents"]}
        failed = {item["id"]: {"error": item["error"]["message"]} for item in reply.get("errors", [])}
        results += [found.get(str(index)) or failed.get(str(index), {"error": "no result"})
                    for index in range(len(documents))]
    return results


def _tidy(item: dict, kind: str) -> dict:
    """Keep the parts of a Language result that the lessons use."""
    if kind == "sentiment":
        opinions = []
        for sentence in item.get("sentences", []):
            words = {f"#/documents/{item['id']}/sentences/{n}/assessments/{m}": assessment["text"]
                     for n, s in enumerate(item["sentences"]) for m, assessment in enumerate(s.get("assessments", []))}
            for target in sentence.get("targets", []):
                opinions.append({"target": target["text"], "sentiment": target["sentiment"],
                                 "words": [words.get(link["ref"], "") for link in target.get("relations", [])]})
        return {"sentiment": item["sentiment"], "scores": item["confidenceScores"], "opinions": opinions}
    if kind == "entities":
        return {"entities": [{"text": e["text"], "category": e["category"]} for e in item["entities"]]}
    if kind == "pii":
        return {"redacted": item["redactedText"],
                "entities": [{"text": e["text"], "category": e["category"]} for e in item["entities"]]}
    if kind == "key_phrases":
        return {"key_phrases": item["keyPhrases"]}
    detected = item["detectedLanguage"]
    return {"language": detected["iso6391Name"], "name": detected["name"], "confidence": detected["confidenceScore"]}


def redact(text: str, categories: list[str] | None = None) -> str:
    """Replace personal details in the text with stars, using Azure Language.

    categories  the kinds of detail to hide, for example ["Email", "PhoneNumber", "CreditCardNumber"].
                Leave it out and everything the service counts as personal is hidden, dates and names included.
    """
    if _offline():
        from ._standin import fake_analyze
        return fake_analyze(text, "pii")["redacted"]
    endpoint, headers = _resource()
    parameters = {"piiCategories": list(categories)} if categories else {}
    body = {"kind": "PiiEntityRecognition", "parameters": parameters,
            "analysisInput": {"documents": [{"id": "0", "text": text[:5000], "language": "en"}]}}
    reply = _call("POST", f"{endpoint}/language/:analyze-text", "Azure Language",
                  params={"api-version": "2023-04-01"}, headers=headers, json=body).json()["results"]
    if reply.get("errors"):
        raise RuntimeError("Azure Language could not read the text: " + reply["errors"][0]["error"]["message"])
    return reply["documents"][0]["redactedText"]


HARMS = ["Hate", "SelfHarm", "Sexual", "Violence"]
SAFETY_VERSION = "2024-09-01"


def harm_scores(text: str) -> dict:
    """Azure AI Content Safety's reading of a text: a severity for each kind of harm.

    0 means none, 2 low, 4 medium, 6 high. Example: {"Hate": 0, "SelfHarm": 0, "Sexual": 0, "Violence": 4}
    """
    if _offline():
        from ._standin import fake_harm
        return fake_harm(text)
    endpoint, headers = _resource()
    reply = _call("POST", f"{endpoint}/contentsafety/text:analyze", "Content Safety",
                  params={"api-version": SAFETY_VERSION}, headers=headers,
                  json={"text": text[:10000], "categories": HARMS, "outputType": "FourSeverityLevels"}).json()
    found = {item["category"]: item.get("severity", 0) for item in reply.get("categoriesAnalysis", [])}
    return {name: found.get(name, 0) for name in HARMS}


def shield(message: str, documents: list[str] | None = None) -> dict:
    """Azure Prompt Shields: does the message, or a document sent with it, carry an attack on the model?

    Returns {"message": True or False, "documents": [True or False for each document]}.
    """
    documents = [document for document in (documents or []) if document]
    if _offline():
        from ._standin import fake_shield
        return fake_shield(message, documents)
    endpoint, headers = _resource()
    reply = _call("POST", f"{endpoint}/contentsafety/text:shieldPrompt", "Prompt Shields",
                  params={"api-version": SAFETY_VERSION}, headers=headers,
                  json={"userPrompt": message[:10000], "documents": [document[:10000] for document in documents]}).json()
    return {"message": bool(reply.get("userPromptAnalysis", {}).get("attackDetected")),
            "documents": [bool(item.get("attackDetected")) for item in reply.get("documentsAnalysis", [])]}


@dataclass
class Document:
    """What Document Intelligence read from one file."""

    text: str                                    # every word, in reading order
    pages: int = 1
    tables: list = field(default_factory=list)   # each table is a list of rows; each row a list of cells
    fields: dict = field(default_factory=dict)   # named fields from a prebuilt model, e.g. "InvoiceTotal"
    confidence: dict = field(default_factory=dict)  # how sure the service is of each field, 0 to 1

    def __str__(self) -> str:
        return self.text


def read_document(path: str | Path, model: str = "read") -> Document:
    """Read a PDF or image with Azure Document Intelligence.

    model is "read" (words only), "layout" (words and tables), "invoice" or "receipt" (named fields).
    """
    if model not in DOCUMENT_MODELS:
        raise ValueError(f"model must be one of {', '.join(DOCUMENT_MODELS)}, not '{model}'")
    path = Path(path)
    if _offline():
        from ._standin import fake_document
        return fake_document(path, model)
    endpoint, headers = _resource()
    url = f"{endpoint}/documentintelligence/documentModels/{DOCUMENT_MODELS[model]}:analyze"
    started = _call("POST", url, "Document Intelligence", params={"api-version": "2024-11-30"},
                    headers=headers | {"Content-Type": "application/octet-stream"}, data=path.read_bytes())
    status_url = started.headers["Operation-Location"]
    for _ in range(120):
        state = _call("GET", status_url, "Document Intelligence", headers=headers).json()
        if state["status"] == "succeeded":
            return _tidy_document(state["analyzeResult"])
        if state["status"] == "failed":
            raise RuntimeError(f"Document Intelligence could not read {path.name}: "
                               f"{state.get('error', {}).get('message', 'no reason given')}")
        time.sleep(1)
    raise RuntimeError(f"Document Intelligence took too long on {path.name}. Run the cell again.")


def _field_value(entry: dict):
    """A field's value in a plain Python form."""
    kind = entry.get("type")
    if kind == "currency":
        return entry.get("valueCurrency", {}).get("amount")
    if kind == "number":
        return entry.get("valueNumber")
    if kind == "date":
        return entry.get("valueDate") or entry.get("content")
    if kind == "address":
        return entry.get("content")
    if kind == "array":
        return [_field_value(item) for item in entry.get("valueArray", [])]
    if kind == "object":
        return {name: _field_value(value) for name, value in entry.get("valueObject", {}).items()}
    return entry.get("valueString") or entry.get("content")


def _tidy_document(result: dict) -> Document:
    tables = []
    for table in result.get("tables", []):
        rows = [["" for _ in range(table["columnCount"])] for _ in range(table["rowCount"])]
        for cell in table["cells"]:
            rows[cell["rowIndex"]][cell["columnIndex"]] = cell.get("content", "")
        tables.append(rows)
    fields, confidence = {}, {}
    for document in result.get("documents", [])[:1]:
        for name, entry in document.get("fields", {}).items():
            fields[name] = _field_value(entry)
            confidence[name] = entry.get("confidence")
    return Document(text=result.get("content", ""), pages=len(result.get("pages", [])) or 1,
                    tables=tables, fields=fields, confidence=confidence)
