"""Evidence retrieval from REAL sources (Wikipedia REST, arXiv API, Crossref REST).

Evidence is created ONLY here, by tools that fetched it. Model-written text never becomes Evidence.
Two modes (env RESEARCH_SOURCES_MODE): 'fixtures' (default; replays recorded real responses -> deterministic tests)
and 'live' (calls the network). The code path after `fetch` is identical in both modes.
"""
import hashlib, json, os, pathlib, re, time, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.parse import quote

import httpx

FIXTURES = pathlib.Path(__file__).resolve().parents[1] / "fixtures"
UA = {"User-Agent": "langgraph-masterclass-capstone/1.0 (educational course project)"}
SOURCES = ("wikipedia", "arxiv", "crossref")

class FixtureMissing(Exception):
    """Replay mode has no recording for this request (treated like a failed source)."""

def _key(source: str, query: str) -> str:
    return f"{source}_{hashlib.sha1(query.encode()).hexdigest()[:12]}.json"

def _strip(html: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html or "")).strip()

# ---------- raw fetchers: return list of Evidence dicts (without ids) ----------
def _get(url, params=None, retries=3):
    for attempt in range(retries + 1):                         # bounded retry with backoff (429 = "slow down")
        try:
            r = httpx.get(url, params=params, headers=UA, timeout=15, follow_redirects=True)
            r.raise_for_status(); return r
        except (httpx.TransportError, httpx.HTTPStatusError) as e:
            retryable = isinstance(e, httpx.TransportError) or e.response.status_code in (429, 500, 502, 503, 504)
            if attempt == retries or not retryable: raise
            time.sleep(3 * (attempt + 1))

def _wikipedia(query: str, n=2):
    hits = _get("https://en.wikipedia.org/w/rest.php/v1/search/page", {"q": query, "limit": n}).json().get("pages", [])
    out = []
    for h in hits:
        s = _get("https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(h["key"], safe="")).json()
        if s.get("extract"):
            out.append({"source": "wikipedia", "title": s["title"], "url": s["content_urls"]["desktop"]["page"], "quote": s["extract"]})
    return out

def _arxiv(query: str, n=2):
    xml = _get("https://export.arxiv.org/api/query", {"search_query": f"all:{query}", "max_results": n}).text
    ns = {"a": "http://www.w3.org/2005/Atom"}
    return [{"source": "arxiv", "title": _strip(e.findtext("a:title", "", ns)), "url": e.findtext("a:id", "", ns),
             "quote": _strip(e.findtext("a:summary", "", ns))} for e in ET.fromstring(xml).findall("a:entry", ns)]

def _crossref(query: str, n=2):
    items = _get("https://api.crossref.org/works", {"query": query, "rows": n, "select": "title,DOI,container-title,issued,abstract"}).json()["message"]["items"]
    out = []
    for it in items:
        title = (it.get("title") or [""])[0]
        if not title: continue
        year = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
        venue = (it.get("container-title") or [""])[0]
        quote_ = _strip(it.get("abstract", "")) or f"{title} ({venue}{', ' if venue and year else ''}{year or ''})"
        out.append({"source": "crossref", "title": title, "url": "https://doi.org/" + it["DOI"], "quote": quote_})
    return out

FETCHERS = {"wikipedia": _wikipedia, "arxiv": _arxiv, "crossref": _crossref}

# --8<-- [start:search]
def search(source: str, query: str, mode: str | None = None) -> list[dict]:
    """Return Evidence dicts for (source, query). Raises on failure — the graph isolates that failure per source."""
    mode = mode or os.getenv("RESEARCH_SOURCES_MODE", "fixtures")
    path = FIXTURES / _key(source, query)
    if mode == "live":
        items = FETCHERS[source](query)
        stamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    else:
        if not path.exists(): raise FixtureMissing(f"no recording for {source}:{query!r}")
        rec = json.loads(path.read_text()); items, stamp = rec["items"], rec["retrieved_at"]
    return [{**it, "retrieved_at": stamp, "origin": "retrieved"} for it in items]     # origin marks provenance
# --8<-- [end:search]

def record(source: str, query: str) -> int:
    """Fetch live and save as a fixture (used by record_fixtures.py)."""
    items = FETCHERS[source](query)
    FIXTURES.mkdir(exist_ok=True)
    (FIXTURES / _key(source, query)).write_text(json.dumps({"source": source, "query": query, "items": items,
        "retrieved_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}, indent=1))
    return len(items)
