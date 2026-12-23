"""Azure AI Search for Sessions 16 to 20: one index, four ways to search it.

    from bootcamp.search import find, count

Settings (in the line your instructor emailed you, saved with `python -m bootcamp setup`):
    AZURE_SEARCH_ENDPOINT   https://THE-SERVICE.search.windows.net
    AZURE_SEARCH_API_KEY    the class's search-only key: it can look things up but not change anything
    AZURE_SEARCH_INDEX      the class index, larkfield-class

create_index, upload, remove and delete_index change an index, so they need an admin key. In this course
only the instructor uses them, to build the class index.

With BOOTCAMP_OFFLINE=1 a small stand-in index on disk answers instead, so every notebook still runs.
"""
from __future__ import annotations

import re
import time

from . import EMBEDDING_SIZE, _offline, embed, settings

API_VERSION = "2024-07-01"
WAYS = ["keyword", "vector", "hybrid", "semantic"]
SHOWN = "id,document,page,title,text,chunking"

# Every index in the course has the same seven fields. The two text fields are read as English:
# small words such as "the" are dropped, and "nurses" matches "nurse".
FIELDS = [
    {"name": "id", "type": "Edm.String", "key": True, "filterable": True},
    {"name": "document", "type": "Edm.String", "filterable": True, "facetable": True},
    {"name": "page", "type": "Edm.Int32", "filterable": True, "sortable": True},
    {"name": "title", "type": "Edm.String", "searchable": True, "analyzer": "en.microsoft"},
    {"name": "text", "type": "Edm.String", "searchable": True, "analyzer": "en.microsoft"},
    {"name": "chunking", "type": "Edm.String", "filterable": True, "facetable": True},
    {"name": "vector", "type": "Collection(Edm.Single)", "searchable": True, "retrievable": False,
     "dimensions": EMBEDDING_SIZE, "vectorSearchProfile": "course"},
]
VECTOR_SEARCH = {"algorithms": [{"name": "course-hnsw", "kind": "hnsw"}],
                 "profiles": [{"name": "course", "algorithm": "course-hnsw"}]}
SEMANTIC = {"configurations": [{"name": "course", "prioritizedFields": {
    "titleField": {"fieldName": "title"}, "prioritizedContentFields": [{"fieldName": "text"}]}}]}


def _connection() -> tuple[str, dict]:
    values = settings()
    endpoint, key = values.get("AZURE_SEARCH_ENDPOINT"), values.get("AZURE_SEARCH_API_KEY")
    if not endpoint or not key:
        raise RuntimeError("Missing settings: AZURE_SEARCH_ENDPOINT and AZURE_SEARCH_API_KEY. Your instructor gives you "
                           "both. In the terminal, run:  python -m bootcamp setup  and paste them.")
    return endpoint.rstrip("/"), {"api-key": key, "Content-Type": "application/json"}


def index_name(name: str | None = None) -> str:
    """The index to use: the name given, or AZURE_SEARCH_INDEX from your settings."""
    name = name or ("larkfield-offline" if _offline() else settings().get("AZURE_SEARCH_INDEX"))
    if not name:
        raise RuntimeError("Missing setting: AZURE_SEARCH_INDEX. It is in the settings line your instructor emailed you. "
                           "In the terminal, run:  python -m bootcamp setup  and paste that line again.")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{1,126}[a-z0-9]", name) or "--" in name:
        raise ValueError(f"'{name}' cannot be an index name. Use lowercase letters, digits and single dashes.")
    return name


def _request(method: str, path: str, body: dict | None = None, allow: tuple = ()):
    """One request to the search service, with the common failures explained."""
    import requests
    endpoint, headers = _connection()
    url = f"{endpoint}{path}"
    for attempt in range(5):
        try:
            response = requests.request(method, url, params={"api-version": API_VERSION}, headers=headers, json=body, timeout=120)
        except requests.RequestException:
            raise RuntimeError("Could not reach the search service. Check AZURE_SEARCH_ENDPOINT and your internet connection.") from None
        if response.status_code in (429, 503) and attempt < 4:
            time.sleep(float(response.headers.get("Retry-After", 2 ** attempt)))
            continue
        break
    if response.status_code in allow or response.status_code < 400:
        return response
    try:
        detail = response.json().get("error", {}).get("message", response.text[:300])
    except ValueError:
        detail = response.text[:300]
    if response.status_code in (401, 403):
        raise RuntimeError(f"The search service said no (error {response.status_code}). If you were searching, check "
                           "AZURE_SEARCH_API_KEY. If you were changing the index: the class key can search but not change "
                           "anything, so creating, uploading and deleting are for your instructor.")
    if response.status_code == 404:
        raise RuntimeError(f"The search service found nothing at {path.split('?')[0]} (error 404). "
                           "If the index does not exist yet, run create_index() first.")
    raise RuntimeError(f"The search service refused the request (error {response.status_code}): {detail}")


# ---------- the service and the index ----------

def service_info() -> dict:
    """What the search service holds: its indexes, and how much of its allowance is used."""
    if _offline():
        from ._standin import fake_index_names
        names = fake_index_names()
        return {"indexes": names, "index_limit": 3, "storage_mb": 0.0, "storage_limit_mb": 50.0}
    counters = _request("GET", "/servicestats").json()["counters"]
    names = [entry["name"] for entry in _request("GET", "/indexes?$select=name").json()["value"]]
    megabytes = 1024 * 1024
    return {"indexes": names, "index_limit": counters["indexesCount"].get("quota"),
            "storage_mb": round(counters["storageSize"]["usage"] / megabytes, 2),
            "storage_limit_mb": round((counters["storageSize"].get("quota") or 0) / megabytes, 1)}


def create_index(name: str | None = None, fresh: bool = False) -> list[dict]:
    """Create an index with the course's seven fields (instructor only: it needs an admin key). Returns the fields, one row each.

    Running it again changes nothing. fresh=True deletes the index and everything in it first.
    """
    name = index_name(name)
    if _offline():
        from ._standin import fake_create_index
        fake_create_index(name, fresh)
        return describe_fields()
    if fresh:
        _request("DELETE", f"/indexes/{name}", allow=(404,))
    body = {"name": name, "fields": FIELDS, "vectorSearch": VECTOR_SEARCH, "semantic": SEMANTIC}
    response = _request("PUT", f"/indexes/{name}", body, allow=(400,))
    if response.status_code == 400:
        detail = response.json().get("error", {}).get("message", "")
        if "semantic" not in detail.lower():
            raise RuntimeError(f"The search service refused the index (error 400): {detail}")
        body.pop("semantic")                       # a service without semantic ranking: the index works without it
        _request("PUT", f"/indexes/{name}", body)
    return describe_fields()


def describe_fields() -> list[dict]:
    """The index's fields and what each one can do, for showing as a table."""
    rows = []
    for field in FIELDS:
        vector = field["type"].startswith("Collection")
        rows.append({"field": field["name"],
                     "holds": f"{field['dimensions']} numbers" if vector else {"Edm.String": "text", "Edm.Int32": "whole number"}[field["type"]],
                     "key": "yes" if field.get("key") else "",
                     "keyword search": "yes" if field.get("searchable") and not vector else "",
                     "vector search": "yes" if vector else "",
                     "filter": "yes" if field.get("filterable") else ""})
    return rows


def delete_index(name: str | None = None) -> None:
    """Delete the index and everything in it."""
    name = index_name(name)
    if _offline():
        from ._standin import fake_delete_index
        return fake_delete_index(name)
    _request("DELETE", f"/indexes/{name}", allow=(404,))


# ---------- putting documents in ----------

def _text_to_embed(record: dict) -> str:
    title, text = str(record["title"]).strip(), str(record["text"])
    return text if not title or title.lower() in text.lower() else f"{title}\n{text}"


def upload(records: list[dict], name: str | None = None) -> int:
    """Put records into the index, replacing any with the same id. Returns how many were sent.

    A record needs id, document, page, title and text. chunking defaults to "page".
    A record without a vector gets one from embed(): its text, with the title in front
    when the text does not already hold the title.
    """
    name = index_name(name)
    records = [dict(record) for record in records]
    for record in records:
        missing = [field for field in ("id", "document", "page", "title", "text") if field not in record]
        if missing:
            raise ValueError(f"A record is missing {', '.join(missing)}: {str(record)[:80]}")
        if not re.fullmatch(r"[A-Za-z0-9_\-=]+", str(record["id"])):
            raise ValueError(f"The id '{record['id']}' may only hold letters, digits, dashes, underscores and equals signs.")
        record.setdefault("chunking", "page")
    need = [record for record in records if "vector" not in record]
    for record, vector in zip(need, embed([_text_to_embed(record) for record in need])):
        record["vector"] = vector
    if _offline():
        from ._standin import fake_upload
        return fake_upload(name, records)
    for start in range(0, len(records), 100):
        batch = [{"@search.action": "mergeOrUpload"} | {field["name"]: record[field["name"]] for field in FIELDS}
                 for record in records[start:start + 100]]
        result = _request("POST", f"/indexes/{name}/docs/index", {"value": batch}, allow=(207,)).json()
        failed = [item for item in result.get("value", []) if not item.get("status")]
        if failed:
            raise RuntimeError(f"The index refused {len(failed)} records. First reason: {failed[0].get('errorMessage')}")
    return len(records)


def count(where: str | None = None, name: str | None = None, wait_for: int | None = None) -> int:
    """How many records the index holds, or how many match a filter such as "chunking eq 'page'".

    A new upload takes a moment to become searchable. wait_for=253 waits until the count reaches 253.
    """
    name = index_name(name)
    if _offline():
        from ._standin import fake_find
        return len(fake_find(name, "", "all", 100000, where))
    for _ in range(30):
        body = {"search": "*", "count": True, "top": 0} | ({"filter": where} if where else {})
        found = _request("POST", f"/indexes/{name}/docs/search", body).json()["@odata.count"]
        if wait_for is None or found >= wait_for:
            break
        time.sleep(1)
    return found


def remove(where: str, name: str | None = None) -> int:
    """Delete every record that matches a filter, such as "document eq 'store_directory.md'". Returns how many."""
    name = index_name(name)
    if _offline():
        from ._standin import fake_remove
        return fake_remove(name, where)
    total, removed = count(where, name), 0
    while removed < total:
        body = {"search": "*", "filter": where, "select": "id", "top": 1000}
        ids = [item["id"] for item in _request("POST", f"/indexes/{name}/docs/search", body).json()["value"]]
        if not ids:
            break
        _request("POST", f"/indexes/{name}/docs/index", {"value": [{"@search.action": "delete", "id": one} for one in ids]})
        removed += len(ids)
        for _ in range(30):                        # a deletion takes a moment to show
            if count(where, name) <= total - removed:
                break
            time.sleep(1)
    return removed


# ---------- searching ----------

def find(question: str, how: str = "hybrid", k: int = 3, where: str | None = None, name: str | None = None) -> list[dict]:
    """Search the index. Returns the k best records, best first, each with its score.

    how    "keyword"   match the question's words (BM25 scoring)
           "vector"    match the question's meaning (embeddings)
           "hybrid"    both at once, merged into one ranking
           "semantic"  hybrid, then a ranking model reads the best results and reorders them
    where  a filter, for example "document eq 'staff_handbook.pdf'" or "chunking eq 'section'"
    """
    if how not in WAYS:
        raise ValueError(f"how must be one of {', '.join(WAYS)}, not '{how}'")
    name = index_name(name)
    if _offline():
        from ._standin import fake_find
        return fake_find(name, question, how, k, where)
    body: dict = {"top": k, "select": SHOWN}
    if where:
        body["filter"] = where
    if how != "vector":
        body["search"] = re.sub(r'[+|"()*~\\/:^\[\]{}!&]', " ", question).replace(" -", " ")
        body["searchFields"] = "title,text"
    if how != "keyword":
        # exhaustive: compare with every record, so the same search always gives the same answer
        body["vectorQueries"] = [{"kind": "vector", "vector": embed(question)[0], "fields": "vector", "k": max(k, 50),
                                  "exhaustive": True}]
    if how == "semantic":
        body["queryType"], body["semanticConfiguration"] = "semantic", "course"
    response = _request("POST", f"/indexes/{name}/docs/search", body, allow=(400, 403) if how == "semantic" else ())
    if response.status_code >= 400:
        detail = response.json().get("error", {}).get("message", response.text[:300])
        raise RuntimeError("This search service cannot do semantic ranking right now. Either its plan does not include it, "
                           f"or this month's free allowance is used up. Azure said: {detail}")
    results = []
    for item in response.json()["value"]:
        record = {field: item.get(field) for field in SHOWN.split(",")}
        record["score"] = round(item.get("@search.rerankerScore") if how == "semantic" and item.get("@search.rerankerScore") is not None
                                else item["@search.score"], 4)
        results.append(record)
    return results


__all__ = ["create_index", "describe_fields", "delete_index", "upload", "count", "remove", "find", "index_name",
           "service_info", "WAYS", "FIELDS"]
