"""Tiny SVG kit: consistent nodes, arrows, glow, panels. All diagrams are built from this."""
from html import escape
from tokens import *

def header(w, h, title=None):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT_TEXT}, sans-serif">
<defs>
 <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#{NAVY}"/><stop offset="1" stop-color="#F4F7FC"/></linearGradient>
 <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 <linearGradient id="gcyan" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#{CYAN}"/><stop offset="1" stop-color="#{BLUE}"/></linearGradient>
 <marker id="arr" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" refX="13" refY="8" orient="auto"><path d="M0,1 L15,8 L0,15 z" fill="#{CYAN}"/></marker>
 <marker id="arrm" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" refX="13" refY="8" orient="auto"><path d="M0,1 L15,8 L0,15 z" fill="#{MUTED}"/></marker>
 <marker id="arra" markerUnits="userSpaceOnUse" markerWidth="16" markerHeight="16" refX="13" refY="8" orient="auto"><path d="M0,1 L15,8 L0,15 z" fill="#{AMBER}"/></marker>
</defs>
<rect width="{w}" height="{h}" fill="url(#bg)"/>
'''

def grid(w, h, step=48, opacity=0.06):
    opacity = opacity * 0.9
    s = ""
    for x in range(0, w, step): s += f'<line x1="{x}" y1="0" x2="{x}" y2="{h}" stroke="#{NAVY_3}" stroke-opacity="{opacity*6}"/>'
    for y in range(0, h, step): s += f'<line x1="0" y1="{y}" x2="{w}" y2="{y}" stroke="#{NAVY_3}" stroke-opacity="{opacity*6}"/>'
    return s

def text(x, y, t, size=22, fill=INK, anchor="middle", weight=500, mono=False, opacity=1):
    ff = f' font-family="{FONT_CODE}, monospace"' if mono else ""
    return f'<text x="{x}" y="{y}" fill="#{fill}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill-opacity="{opacity}"{ff}>{escape(t)}</text>'

def node(cx, cy, label, w=150, h=56, kind="cyan", sub=None, size=20):
    col = {"cyan": CYAN, "blue": BLUE, "amber": AMBER, "green": GREEN, "violet": VIOLET, "red": RED, "muted": MUTED}[kind]
    x, y = cx - w/2, cy - h/2
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" fill="#{NAVY_2}" stroke="#{col}" stroke-width="2.5" filter="url(#glow)"/>'
    if sub:
        s += text(cx, cy-3, label, size, INK, weight=700) + text(cx, cy+h*0.30, sub, size*0.62, col, weight=500)
    else:
        s += text(cx, cy + size*0.35, label, size, INK, weight=700)
    return s

def pill(cx, cy, label, w=110, h=40, kind="cyan", size=17):
    col = {"cyan": CYAN, "green": GREEN, "amber": AMBER, "muted": MUTED, "violet": VIOLET}[kind]
    return (f'<rect x="{cx-w/2}" y="{cy-h/2}" width="{w}" height="{h}" rx="{h/2}" fill="#{col}" fill-opacity="0.12" stroke="#{col}" stroke-width="2"/>'
            + text(cx, cy + size*0.35, label, size, col, weight=700))

def arrow(x1, y1, x2, y2, kind="cyan", dashed=False, curve=0, width=3):
    col = {"cyan": CYAN, "muted": MUTED, "amber": AMBER}[kind]
    mk = {"cyan": "arr", "muted": "arrm", "amber": "arra"}[kind]
    dash = ' stroke-dasharray="9 7"' if dashed else ""
    if curve:
        mx, my = (x1+x2)/2, (y1+y2)/2
        d = f"M{x1},{y1} Q{mx},{my+curve} {x2},{y2}"
    else:
        d = f"M{x1},{y1} L{x2},{y2}"
    return f'<path d="{d}" fill="none" stroke="#{col}" stroke-width="{width}"{dash} marker-end="url(#{mk})"/>'

def panel(x, y, w, h, title=None, kind="muted"):
    col = {"cyan": CYAN, "muted": NAVY_3, "red": RED, "green": GREEN}[kind]
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="22" fill="#{NAVY_2}" fill-opacity="0.65" stroke="#{col}" stroke-width="2"/>'
    if title: s += text(x+28, y+44, title, 26, col if kind != "muted" else MUTED, anchor="start", weight=700)
    return s

def footer(): return "</svg>"
