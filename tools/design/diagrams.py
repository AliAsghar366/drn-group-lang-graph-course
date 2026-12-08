"""Diagram engine: flow diagrams from compact specs + ELI5 analogy scenes from an icon set. Writes SVG to assets/src."""
import math, pathlib
from svgkit import *
from html import escape
OUT = pathlib.Path(__file__).resolve().parents[2] / "assets" / "src"; OUT.mkdir(parents=True, exist_ok=True)
COL = {"cyan": CYAN, "blue": BLUE, "amber": AMBER, "green": GREEN, "violet": VIOLET, "red": RED, "muted": MUTED}

def _edge_point(cx, cy, w, h, tx, ty):
    """Where the line from the node centre towards (tx,ty) leaves the node's rectangle."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0: return cx, cy
    k = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
    return cx + dx * k, cy + dy * k

def flow(name, nodes, edges, W=1500, H=720, title=None, groups=(), notes=()):
    """nodes: {id: (x%, y%, label, kind, sub?, w?)}  edges: [(a, b, kind?, label?, curve?)]  groups: [(x%,y%,w%,h%,title,kind)]
    notes: [(x%, y%, text, kind)] free text"""
    if W == 1500: W, H = 1100, int(H * 0.9)   # tighter canvas => larger type on the slide
    s = header(W, H) + grid(W, H, 48, 0.04)
    if title: s += text(W / 2, 52, title, 28, WHITE, weight=800)
    for gx, gy, gw, gh, gt, gk in groups:
        s += panel(gx / 100 * W, gy / 100 * H, gw / 100 * W, gh / 100 * H, gt, gk)
    geo = {}
    for nid, spec in nodes.items():
        x, y, label, kind = spec[:4]; sub = spec[4] if len(spec) > 4 else None; w = spec[5] if len(spec) > 5 else 170
        cx, cy = x / 100 * W, (H * 0.24 + y / 100 * H * 0.70 if title else y / 100 * H); h = 66 if sub else 58; geo[nid] = (cx, cy, w, h)
    for e in edges:
        a, b = e[0], e[1]; ek = e[2] if len(e) > 2 and e[2] else "cyan"; lab = e[3] if len(e) > 3 else None; curve = e[4] if len(e) > 4 else 0
        (ax, ay, aw, ah), (bx, by, bw, bh) = geo[a], geo[b]
        p1 = _edge_point(ax, ay, aw + 10, ah + 10, bx, by); p2 = _edge_point(bx, by, bw + 18, bh + 18, ax, ay)
        s += arrow(p1[0], p1[1], p2[0], p2[1], ek if ek in ("cyan", "muted", "amber") else "cyan", dashed=(ek == "muted"), curve=curve)
        if lab:
            mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + curve / 2
            s += f'<rect x="{mx - len(lab) * 5.2 - 8}" y="{my - 17}" width="{len(lab) * 10.4 + 16}" height="26" rx="13" fill="#{NAVY}" fill-opacity="0.92"/>' + text(mx, my + 2, lab, 16, AMBER if ek == "amber" else MUTED, weight=600)
    for nid, spec in nodes.items():
        x, y, label, kind = spec[:4]; sub = spec[4] if len(spec) > 4 else None; w = spec[5] if len(spec) > 5 else 170
        cx, cy, _, h = geo[nid]
        if kind == "pill": s += pill(cx, cy, label, w if len(spec) > 5 else 110, 40, sub or "green")
        else: s += node(cx, cy, label, w, h, kind, sub, 19)
    for nx, ny, t, k in notes:
        s += text(nx / 100 * W, ny / 100 * H, t, 20, COL.get(k, MUTED), weight=600)
    (OUT / f"{name}.svg").write_text(s + footer()); return name

# ------------------------------------------------------------------ icons (drawn in a 100x100 box, centred at 0,0)
def _g(body, col): return f'<g fill="none" stroke="#{col}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
ICONS = {
 "book":      lambda c: _g('<path d="M-38,-30 L0,-22 L38,-30 L38,30 L0,38 L-38,30 Z"/><path d="M0,-22 L0,38"/>', c),
 "bookmark":  lambda c: _g('<path d="M-14,-40 L14,-40 L14,38 L0,24 L-14,38 Z" fill="#%s" fill-opacity="0.25"/>' % c, c),
 "switch":    lambda c: _g('<path d="M-40,20 L-5,20 L35,-25 M-5,20 L40,20"/><circle cx="-5" cy="20" r="6" fill="#%s"/>' % c, c),
 "notebook":  lambda c: _g('<rect x="-28" y="-38" width="56" height="76" rx="6"/><path d="M-14,-18 L16,-18 M-14,0 L16,0 M-14,18 L6,18"/>', c),
 "hands":     lambda c: _g('<path d="M-36,10 L-10,-18 L10,-8 L36,-30 M-30,30 L30,30"/><circle cx="-36" cy="10" r="6" fill="#%s"/><circle cx="36" cy="-30" r="6" fill="#%s"/>' % (c, c), c),
 "brain":     lambda c: _g('<circle cx="-14" cy="-6" r="22"/><circle cx="14" cy="-6" r="22"/><path d="M0,-28 L0,22 M-20,28 Q0,40 20,28"/>', c),
 "person":    lambda c: _g('<circle cx="0" cy="-22" r="14"/><path d="M-30,38 Q-30,6 0,6 Q30,6 30,38"/>', c),
 "manager":   lambda c: _g('<circle cx="-12" cy="-24" r="13"/><path d="M-40,34 Q-40,4 -12,4 Q16,4 16,34"/><rect x="18" y="-8" width="26" height="36" rx="4"/><path d="M24,4 L38,4 M24,14 L38,14"/>', c),
 "pause":     lambda c: _g('<circle r="36"/><path d="M-10,-16 L-10,16 M10,-16 L10,16"/>', c),
 "blackbox":  lambda c: _g('<rect x="-36" y="-26" width="72" height="52" rx="8" fill="#%s" fill-opacity="0.2"/><circle cx="0" cy="0" r="12"/><path d="M-36,-10 L36,-10"/>' % c, c),
 "bowl":      lambda c: _g('<path d="M-38,-4 L38,-4 Q36,34 0,34 Q-36,34 -38,-4 Z"/><path d="M-14,-14 Q-6,-30 -14,-38 M8,-14 Q16,-30 8,-38"/>', c),
 "envelope":  lambda c: _g('<rect x="-38" y="-26" width="76" height="52" rx="6"/><path d="M-38,-26 L0,6 L38,-26"/>', c),
 "report":    lambda c: _g('<rect x="-30" y="-38" width="60" height="76" rx="6"/><path d="M-16,-16 L-2,-16 M-16,0 L-2,0 M-16,16 L-2,16 M8,-16 L16,-16 M8,0 L16,0 M8,16 L16,16"/>', c),
 "waiter":    lambda c: _g('<circle cx="-10" cy="-26" r="12"/><path d="M-34,34 Q-34,4 -10,4 Q14,4 14,34"/><path d="M18,-4 L44,-4 M31,-4 L31,-16"/><circle cx="31" cy="-20" r="6"/>', c),
 "drops":     lambda c: _g('<path d="M-24,-30 Q-34,-10 -24,-2 Q-14,-10 -24,-30 Z"/><path d="M4,-34 Q-8,-8 4,4 Q16,-8 4,-34 Z"/><path d="M28,-14 Q20,0 28,8 Q36,0 28,-14 Z"/><path d="M-36,28 L36,28"/>', c),
 "whiteboard":lambda c: _g('<rect x="-42" y="-30" width="84" height="56" rx="6"/><path d="M-26,-12 L-6,-12 M-26,2 L16,2 M-26,16 L4,16"/><path d="M-20,38 L-30,46 M20,38 L30,46"/>', c),
 "gear":      lambda c: _g('<circle r="14"/><circle r="30" stroke-dasharray="10 8"/>', c),
 "lock":      lambda c: _g('<rect x="-26" y="-4" width="52" height="40" rx="6"/><path d="M-16,-4 L-16,-18 Q-16,-34 0,-34 Q16,-34 16,-18 L16,-4"/>', c),
 "shield":    lambda c: _g('<path d="M0,-40 L34,-26 L34,4 Q34,28 0,42 Q-34,28 -34,4 L-34,-26 Z"/><path d="M-12,2 L-3,12 L14,-10"/>', c),
 "magnifier": lambda c: _g('<circle cx="-8" cy="-8" r="24"/><path d="M10,10 L38,38"/>', c),
 "folder":    lambda c: _g('<path d="M-40,-26 L-12,-26 L-4,-16 L40,-16 L40,28 L-40,28 Z"/>', c),
 "clock":     lambda c: _g('<circle r="36"/><path d="M0,-20 L0,0 L16,10"/>', c),
 "cloud":     lambda c: _g('<path d="M-30,22 Q-44,22 -44,6 Q-44,-8 -28,-8 Q-24,-30 0,-30 Q24,-30 28,-8 Q44,-8 44,8 Q44,22 28,22 Z"/>', c),
 "bolt":      lambda c: _g('<path d="M8,-40 L-20,4 L0,4 L-8,40 L22,-8 L2,-8 Z" fill="#%s" fill-opacity="0.25"/>' % c, c),
 "chat":      lambda c: _g('<path d="M-38,-30 L38,-30 L38,16 L-8,16 L-26,34 L-24,16 L-38,16 Z"/>', c),
 "tree":      lambda c: _g('<circle cy="-28" r="9"/><circle cx="-26" cy="8" r="9"/><circle cx="26" cy="8" r="9"/><path d="M-5,-21 L-21,2 M5,-21 L21,2 M-26,17 L-26,36 M26,17 L26,36"/>', c),
}

def scene(name, headline, items, bottom, W=1500, H=700, kind_cols=None):
    """ELI5 analogy scene. items: [(icon, label, sublabel, role)] role 'real' (amber, the everyday thing) or 'tech' (cyan, the LangGraph thing).
    Rendered as a row: real-world objects on top, '=' mapping arrows, LangGraph terms below."""
    s = header(W, H) + grid(W, H, 48, 0.04)
    s += text(W / 2, 64, headline, 33, WHITE, weight=800)
    n = len(items); gap = (W - 160) / n
    s += f'<text x="70" y="140" fill="#{AMBER}" font-size="20" font-weight="700" letter-spacing="2">IMAGINE…</text>'
    s += f'<text x="70" y="430" fill="#{CYAN}" font-size="20" font-weight="700" letter-spacing="2">IN LANGGRAPH…</text>'
    for i, (icon, real, tech, desc) in enumerate(items):
        cx = 80 + gap * (i + 0.5)
        s += f'<rect x="{cx-100}" y="160" width="200" height="200" rx="26" fill="#{NAVY_2}" stroke="#{AMBER}" stroke-width="2.5"/>'
        s += f'<g transform="translate({cx},232) scale(1.05)">{ICONS[icon](AMBER)}</g>' + text(cx, 328, real, 22, WHITE, weight=700)
        s += arrow(cx, 368, cx, 452, "cyan", width=4) + text(cx + 18, 414, "is like", 15, MUTED, anchor="start")
        s += f'<rect x="{cx-100}" y="462" width="200" height="110" rx="22" fill="#{NAVY_2}" stroke="#{CYAN}" stroke-width="2.5" filter="url(#glow)"/>'
        s += text(cx, 506, tech, 24, CYAN, weight=800, mono=True) + text(cx, 540, desc, 16, MUTED)
    s += text(W / 2, H - 58, bottom, 22, MUTED, weight=600)
    (OUT / f"{name}.svg").write_text(s + footer()); return name

def hero(name, label, W=1920, H=1080, seed=1):
    import random; random.seed(seed)
    s = header(W, H) + grid(W, H, 60, 0.05)
    pts = [(1180 + random.randint(-40, 40) + (i % 3) * 230, 170 + (i // 3) * 190 + random.randint(-30, 30)) for i in range(12)]
    for i, (x1, y1) in enumerate(pts):
        for j in (i + 1, i + 3):
            if j < len(pts) and not (j == i + 1 and j % 3 == 0):
                x2, y2 = pts[j]; s += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#{CYAN}" stroke-opacity="0.45" stroke-width="3"/>'
    for i, (x, y) in enumerate(pts):
        r = 26 if i in (0, 5, 10) else 16; c = CYAN if i % 2 == 0 else BLUE
        s += f'<circle cx="{x}" cy="{y}" r="{r+16}" fill="#{c}" fill-opacity="0.10"/><circle cx="{x}" cy="{y}" r="{r}" fill="#{NAVY_2}" stroke="#{c}" stroke-width="4" filter="url(#glow)"/>'
    x, y = pts[0]; x2, y2 = pts[1]; s += f'<rect x="{(x+x2)/2-17}" y="{(y+y2)/2-11}" width="34" height="22" rx="6" fill="#{AMBER}" filter="url(#glow)"/>'
    s += text(pts[0][0], pts[0][1] - 44, "START", 24, CYAN, weight=800) + text(pts[-1][0], pts[-1][1] + 62, "END", 24, GREEN, weight=800)
    (OUT / f"{name}.svg").write_text(s + footer()); return name
