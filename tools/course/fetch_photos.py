"""Download CC-licensed photos from Wikimedia Commons (one API call per photo, throttled, resumable).
Usage: python tools/course/fetch_photos.py [key ...]   (no keys = all missing)"""
import sys, json, time, pathlib, re, html, urllib.request, urllib.parse, urllib.error
ROOT = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from content.photos import Q
OUT = ROOT / "assets" / "photos"; OUT.mkdir(parents=True, exist_ok=True)
MAN = OUT / "manifest.json"; UA = "LangGraphCourseBuilder/1.0 (educational slide deck; polite, throttled)"
OK = re.compile(r"^(public domain|pd|cc0|cc[ -]by(-sa)?[ -]\d|cc[ -]by(-sa)?$|cc[ -]zero)", re.I)
def get(url, binary=False, tries=30):
    for t in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as r: d = r.read()
            if not binary and d.startswith(b"You are making too many"): raise urllib.error.HTTPError(url, 429, "rl", {}, None)
            return d
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("retry-after", 0) or 0) if e.headers else 0
            time.sleep(min(max(wait, 30), 60) + 2)
        except Exception: time.sleep(10 * (t + 1))
    raise RuntimeError("giving up: " + url)
def strip(s): return html.unescape(re.sub(r"<[^>]+>", "", s or "")).strip()
def find(q):
    p = dict(action="query", format="json", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=15,
             prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth=1600)
    d = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p)))
    pages = sorted(d.get("query", {}).get("pages", {}).values(), key=lambda x: x.get("index", 99))
    for pg in pages:
        ii = (pg.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {}); lic = strip(md.get("LicenseShortName", {}).get("value"))
        if ii.get("mime") != "image/jpeg" or not OK.match(lic): continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        if w < 1400 or not (1.25 <= w / h <= 2.3): continue
        if strip(md.get("Restrictions", {}).get("value")): continue
        return dict(title=pg["title"], url=ii["thumburl"], page=ii["descriptionurl"], license=lic, author=strip(md.get("Artist", {}).get("value"))[:120] or "unknown",
                    licurl=strip(md.get("LicenseUrl", {}).get("value")), desc=strip(md.get("ImageDescription", {}).get("value"))[:140])
def main():
    man = json.loads(MAN.read_text()) if MAN.exists() else {}
    keys = sys.argv[1:] or list(Q)
    for k in keys:
        if k in man and (OUT / f"{k}.jpg").exists(): continue
        try:
            time.sleep(30); r = find(Q[k])
            if not r: print("NO MATCH", k, Q[k], flush=True); continue
            (OUT / f"{k}.jpg").write_bytes(get(r["url"], binary=True)); man[k] = dict(r, query=Q[k]); MAN.write_text(json.dumps(man, indent=1))
            print("ok", k, r["license"], r["title"], flush=True)
        except Exception as e: print("FAIL", k, e, flush=True)
if __name__ == "__main__": main()
