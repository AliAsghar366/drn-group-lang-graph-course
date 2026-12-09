"""Render a day's spec (content/dayNN.py: DAY dict) into PPTX. Usage: python tools/course/build_deck.py 1 [2 ...]"""
import sys, pathlib, importlib, json
R = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(R / "tools/design"), str(R / "tools/course"), str(R)]
from pptx_theme import *
import tokens
from PIL import Image
from dsl import flat
COLS = {"c": CYAN, "b": BLUE, "g": GREEN, "a": AMBER, "r": RED, "v": VIOLET}
PNG = R / "assets/png"
def col(k): return COLS.get(k, k)
def png(asset):
    p = PNG / f"{asset}.png"; assert p.exists(), f"missing asset {p}"
    w, h = Image.open(p).size; return p, w, h

PH = R / "assets/photos"
def photo_for(key):
    f, m = PH / f"{key}.jpg", PH / "manifest.json"
    if not f.exists() or not m.exists(): return None
    d = json.loads(m.read_text()).get(key)
    if not d: return None
    au = " ".join(d["author"].split()); d["author"] = au; au = au if len(au) <= 36 else au[:34].rstrip() + "…"
    return dict(path=str(f), credit=f"Photo: {au} · {d['license']} · Wikimedia Commons", full=f"{d['title']} — {d['author']} — {d['license']} — {d['page']}")

def build(n):
    mod = importlib.import_module(f"content.day{n:02d}"); D = mod.DAY
    deck = Deck(D["label"]); slides = flat(D["slides"]); labdir = R / "langgraph_masterclass" / D["dir"]
    for i, sl in enumerate(slides, 1):
        k = sl["kind"]; notes = sl.get("notes") or None; before = len(deck.warnings)
        key = f"T{n}" if k == "title" else (sl.get("asset") if k in ("img", "concept") and sl.get("asset") else f"C{n}-{i-1}"); ph = photo_for(key) if k in ("title", "img", "concept") else None
        if ph: notes = ((notes or "") + f"\n\nPhoto (analogy, not a screenshot): {ph['full']}").strip()
        if k == "title": deck.title_slide(ph or png(D["hero"])[0], sl["kicker"], sl["title"], sl["subtitle"], sl["meta"], notes)
        elif k == "img":
            p, w, h = png(sl["asset"]); deck.image_slide(sl["tag"], sl["title"], p, w, h, sl["caption"], notes, col(sl["color"]), photo=ph, lead=bool(ph) and sl["asset"].startswith("I"))
        elif k == "concept":
            if sl["asset"]: p, w, h = png(sl["asset"]); deck.concept_slide(sl["tag"], sl["title"], [(b[0], col(b[1])) if isinstance(b, tuple) else b for b in sl["bullets"]], p, w, h, notes, col(sl["color"]), photo=ph)
            else: deck.concept_slide(sl["tag"], sl["title"], [(b[0], col(b[1])) if isinstance(b, tuple) else b for b in sl["bullets"]], notes=notes, tagcolor=col(sl["color"]), photo=ph)
        elif k == "code":
            f, name = sl["ref"].split(":", 1); rng = None
            if "[" in name: name, r_ = name.rstrip("]").split("["); a_, b_ = r_.split(":"); rng = (int(a_ or 0), int(b_) if b_ else None)
            path = next(c for c in (labdir / "labs" / f, labdir / f, labdir / "research_system" / f) if c.exists()); src = snippet(path, name); rel = path.relative_to(labdir.parent)
            if rng: src = "\n".join(src.split("\n")[rng[0]:rng[1]])
            import textwrap; src = textwrap.dedent(src)
            import re
            lines = src.split("\n"); mx = max(len(l) for l in lines)
            if mx > 84 and not sl["size"]:   # drop trailing comments on code lines; the annotation cards carry that meaning
                src = "\n".join(re.sub(r"\s{2,}#.*$", "", l) if re.match(r"\s*[^#\s].*\s{2,}#", l) else l for l in lines); lines = src.split("\n"); mx = max(len(l) for l in lines)
            size = sl["size"] or min(24 if len(lines) <= 7 else 20, int(4.7 * 72 / len(lines) / 1.55), int(6.8 * 72 / (mx * 0.63))); wide = False
            if not sl["size"] and size < 14:
                wide = True; size = min(20, int(3.2 * 72 / len(lines) / 1.55), int(11.1 * 72 / (mx * 0.63)))
            if size < 12: deck.warnings.append(f"slide {i}: code font {size}pt too small ({len(lines)} lines, max {max(len(l) for l in lines)} cols) {sl['ref']}")
            deck.code_slide(sl["tag"], sl["title"], src, str(rel), sl["hl"], [(t, col(c)) for t, c in sl["ann"]], notes, size=size, tagcolor=col(sl["color"]), wide=wide)
        elif k == "out":
            txt = (labdir / "expected_output" / sl["outfile"]).read_text().rstrip("\n").split("\n")
            if sl["lines"]: a, b = sl["lines"]; txt = txt[a:b]
            if len(txt) > 14: deck.warnings.append(f"slide {i}: output {len(txt)} lines, trimming to 14"); txt = txt[:14]
            deck.output_slide(sl["tag"], sl["title"], sl["cmd"], "\n".join(txt), [(t, col(c)) for t, c in sl["bullets"]], f"{D['dir']}/expected_output/{sl['outfile']}", notes)
        elif k == "mistakes": deck.mistakes_slide(sl["tag"], sl["title"], sl["pairs"], notes)
        elif k == "debug": deck.debug_slide(sl["tag"], sl["title"], sl["symptom"], sl["cause"], sl["fix"], notes)
        elif k == "quiz": deck.quiz_slide(sl["tag"], sl["title"], sl["qs"], notes)
        elif k == "challenge": deck.challenge_slide(sl["tag"], sl["title"], sl["task"], sl["hint"], sl["file"], notes)
        elif k == "lab": deck.lab_slide(sl["tag"], sl["title"], sl["goals"], sl["files"], sl["success"], notes)
        elif k == "recap": deck.recap_slide(sl["tag"], sl["title"], sl["bullets"], sl["nxt"], notes)
        else: raise ValueError(k)
        for w_ in deck.warnings[before:]: print(f"  ! Day {n} slide {i} [{sl.get('tag')}]: {w_}")
    out = R / "presentations/pptx" / f"Day_{n:02d}_{D['file']}.pptx"; out.parent.mkdir(parents=True, exist_ok=True); deck.save(out)
    print(f"Day {n}: {len(slides)} slides -> {out.name}  ({len(deck.warnings)} warnings)"); return out

if __name__ == "__main__":
    for n in map(int, sys.argv[1:]): build(n)
