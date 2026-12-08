"""Slide DSL: each constructor returns a dict; build_deck.py renders them. Colour keys: c=cyan b=blue g=green a=amber r=red v=violet."""
def _s(kind, **kw): return dict(kind=kind, **kw)
def title(kicker, title, subtitle, meta, notes=""): return _s("title", kicker=kicker, title=title, subtitle=subtitle, meta=meta, notes=notes)
def img(tag, title, asset, caption=None, notes="", color="c"): return _s("img", tag=tag, title=title, asset=asset, caption=caption, notes=notes, color=color)
def concept(tag, title, bullets, asset=None, notes="", color="c"): return _s("concept", tag=tag, title=title, bullets=bullets, asset=asset, notes=notes, color=color)
def code(tag, title, ref, ann=(), hl=None, notes="", color="c", size=None): return _s("code", tag=tag, title=title, ref=ref, ann=list(ann), hl=hl, notes=notes, color=color, size=size)
def walk(tag, title, ref, steps, notes=""):
    """steps: [(highlight_idx_list, [(text,colour)...])]"""
    return [_s("code", tag=f"{tag} {i+1} of {len(steps)}", title=title, ref=ref, ann=list(a), hl=h, notes=notes, color="c", size=None) for i, (h, a) in enumerate(steps)]
def out(tag, title, cmd, outfile, bullets, notes="", lines=None): return _s("out", tag=tag, title=title, cmd=cmd, outfile=outfile, bullets=list(bullets), notes=notes, lines=lines)
def mistakes(tag, title, pairs, notes=""): return _s("mistakes", tag=tag, title=title, pairs=pairs, notes=notes)
def debug(tag, title, symptom, cause, fix, notes=""): return _s("debug", tag=tag, title=title, symptom=symptom, cause=cause, fix=fix, notes=notes)
def quiz(tag, title, qs, notes=""): return _s("quiz", tag=tag, title=title, qs=qs, notes=notes)
def challenge(tag, title, task, hint, file, notes=""): return _s("challenge", tag=tag, title=title, task=task, hint=hint, file=file, notes=notes)
def lab(tag, title, goals, files, success, notes=""): return _s("lab", tag=tag, title=title, goals=goals, files=files, success=success, notes=notes)
def recap(tag, title, bullets, nxt, notes=""): return _s("recap", tag=tag, title=title, bullets=bullets, nxt=nxt, notes=notes)

def flat(items):
    r = []
    for i in items: r.extend(i) if isinstance(i, list) else r.append(i)
    return r
