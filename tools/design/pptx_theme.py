"""PPTX theme: every slide layout used by the course. Native text (editable), real pictures, speaker notes."""
import re, copy, pathlib
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pygments import lex
from pygments.lexers import PythonLexer
from tokens import *

def rgb(h): return RGBColor.from_string(h)
def blend(fg, bg, t):  # t=0 -> bg, 1 -> fg
    f = [int(fg[i:i+2], 16) for i in (0, 2, 4)]; b = [int(bg[i:i+2], 16) for i in (0, 2, 4)]
    return "".join(f"{round(b[i] + (f[i]-b[i])*t):02X}" for i in range(3))

class Deck:
    def __init__(self, day_label):
        self.prs = Presentation(); self.prs.slide_width = Inches(SLIDE_W); self.prs.slide_height = Inches(SLIDE_H)
        self.day_label = day_label; self.slides = []; self.warnings = []

    # ---------- primitives ----------
    def _blank(self, bg=NAVY):
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])
        s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(bg)
        self.slides.append(s)
        return s

    def text(self, s, x, y, w, h, runs, size=20, color=INK, bold=False, align="l", anchor="t", font=FONT_TEXT, spacing=None):
        self._fit(runs, w, h, size, font, spacing)
        tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame
        tf.word_wrap = True; tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
        paras = runs if isinstance(runs, list) and runs and isinstance(runs[0], list) else [runs if isinstance(runs, list) else [(runs, {})]]
        for i, pr in enumerate(paras):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
            if spacing: p.line_spacing = Pt(spacing)
            for t, o in pr:
                r = p.add_run(); r.text = t; f = r.font
                f.name = o.get("font", font); f.size = Pt(o.get("size", size)); f.bold = o.get("bold", bold)
                f.color.rgb = rgb(o.get("color", color))
        return tb

    def _fit(self, runs, w, h, size, font, spacing):
        import math
        paras = runs if isinstance(runs, list) and runs and isinstance(runs[0], list) else [runs if isinstance(runs, list) else [(runs, {})]]
        total = 0.0
        for pr in paras:
            txt = "".join(t for t, _ in pr); sz = max([o.get("size", size) for _, o in pr] or [size])
            cw = sz * (0.61 if font == FONT_CODE else 0.55) / 72
            lines = max(1, math.ceil(len(txt) * cw / max(w, 0.1))) if "\n" not in txt else sum(max(1, math.ceil(len(l) * cw / w)) for l in txt.split("\n"))
            total += lines * (spacing / 72 if spacing else sz * 1.22 / 72)
        if total > h + 0.12: self.warnings.append(f"slide {len(self.slides)}: text needs ~{total:.2f}in, box is {h:.2f}in: {str(paras[0][0][0])[:40]!r}")

    def rect(self, s, x, y, w, h, fill=NAVY_2, line=None, radius=0.06, lw=1.5):
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        sh.adjustments[0] = radius
        if fill: sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
        else: sh.fill.background()
        if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(lw)
        else: sh.line.fill.background()
        sh.shadow.inherit = False
        return sh

    def picture(self, s, path, x, y, w=None, h=None):
        return s.shapes.add_picture(str(path), Inches(x), Inches(y), Inches(w) if w else None, Inches(h) if h else None)

    def photo(self, s, ph, x, y, w, h, credit_h=0.24):
        """Cover-crop a licensed photo into (x,y,w,h) with a hairline frame and a one-line credit underneath."""
        from PIL import Image
        src = pathlib.Path(ph["path"]); out = pathlib.Path(__file__).resolve().parents[2] / "build" / "crops" / f"{src.stem}_{int(w*100)}x{int(h*100)}.jpg"; out.parent.mkdir(parents=True, exist_ok=True)
        im = Image.open(src).convert("RGB"); tw, th = int(w * 200), int(h * 200); k = max(tw / im.width, th / im.height)
        im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS); l, t = (im.width - tw) // 2, (im.height - th) // 2
        im.crop((l, t, l + tw, t + th)).save(out, quality=88)
        self.picture(s, out, x, y, w=w, h=h); self.rect(s, x, y, w, h, fill=None, line=NAVY_3, radius=0.0, lw=1)
        if credit_h: self.text(s, x, y + h + 0.05, w, credit_h, ph["credit"], size=8.5, color=MUTED, align="r")

    def notes(self, s, text): s.notes_slide.notes_text_frame.text = text

    def _chrome(self, s, tag, title, tagcolor=CYAN):
        self.rect(s, 0.6, 0.52, 0.08, 0.62, fill=tagcolor, radius=0.5)
        self.text(s, 0.82, 0.45, 9, 0.3, tag.upper(), size=12, color=tagcolor, bold=True)
        n = len(title); sz = 30 if n <= 44 else 26 if n <= 52 else 23 if n <= 60 else 20
        self.text(s, 0.82, 0.72, 11.8, 0.6, title, size=sz, bold=True)

    def _footer(self, s):
        n = len(self.slides)
        self.rect(s, 0.6, 7.02, 12.13, 0.012, fill=NAVY_3, radius=0)
        self.text(s, 0.6, 7.1, 9, 0.25, f"LangGraph Masterclass  ·  {self.day_label}", size=10.5, color=MUTED)
        self.text(s, 11.7, 7.1, 1.03, 0.25, str(n), size=10.5, color=MUTED, align="r")

    def _fade(self, s):
        el = etree.fromstring('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>')
        sld = s._element; clr = sld.find('{http://schemas.openxmlformats.org/presentationml/2006/main}clrMapOvr')
        (clr if clr is not None else sld.find('{http://schemas.openxmlformats.org/presentationml/2006/main}cSld')).addnext(el)

    def done(self, s, notes=None, footer=True):
        if footer: self._footer(s)
        self._fade(s)
        if notes: self.notes(s, notes)
        return s

    # ---------- layouts ----------
    def title_slide(self, hero, kicker, title, subtitle, meta, notes=None):
        s = self._blank()
        if isinstance(hero, dict):
            self.photo(s, hero, 7.35, 0, SLIDE_W - 7.35, SLIDE_H, credit_h=0)
            self.rect(s, 7.35, 7.1, SLIDE_W - 7.35, 0.4, fill=WHITE, radius=0); self.text(s, 7.5, 7.18, SLIDE_W - 7.65, 0.25, hero["credit"], size=8.5, color=MUTED, align="r")
        self.rect(s, 0.8, 1.55, 0.1, 3.1, fill=CYAN, radius=0.5)
        self.text(s, 1.15, 1.5, 6, 0.4, kicker.upper(), size=16, color=CYAN, bold=True)
        self.text(s, 1.15, 1.95, 6.1, 2.1, title, size=46, bold=True)
        self.text(s, 1.15, 4.15, 5.8, 1.5, subtitle, size=21, color=MUTED)
        self.text(s, 1.15, 6.5, 6, 0.4, meta, size=14, color=MUTED)
        return self.done(s, notes, footer=False)

    def image_slide(self, tag, title, img, img_w, img_h, caption=None, notes=None, tagcolor=CYAN, photo=None, lead=False):
        s = self._blank(); self._chrome(s, tag, title, tagcolor)
        top = 1.5
        if photo and lead:        # analogy slide: the photo leads, the mapping card sits beside it
            pw = 6.4 if img_w / img_h < 1.3 else 4.6
            self.photo(s, photo, 0.6, top, pw, 4.75)
            x = 0.6 + pw + 0.28; k = min((12.73 - x) / img_w, 4.75 / img_h); w, h = img_w * k, img_h * k
            self.picture(s, img, x, top, w=w, h=h)
            if caption: self.text(s, 0.6, top + 4.75 + 0.45, 12.13, 0.5, caption, size=17, color=MUTED)
            return self.done(s, notes)
        avail_h = (4.75 if caption else 5.35); avail_w = 8.35 if photo else 12.13
        k = min(avail_w / img_w, avail_h / img_h); w, h = img_w * k, img_h * k; x = 0.6 if photo else (SLIDE_W - w) / 2
        self.rect(s, x - 0.04, top - 0.04, w + 0.08, h + 0.08, fill=None, line=NAVY_3, radius=0.02)
        self.picture(s, img, x, top, w=w, h=h)
        if photo: self.photo(s, photo, 9.3, top, 3.43, 3.9)
        if caption: self.text(s, 0.6 if photo else 0.82, top + h + 0.22, (8.35 if photo else 11.7), 0.9 if photo else 0.5, caption, size=17, color=MUTED, align="l" if photo else "c")
        return self.done(s, notes)

    def code_slide(self, tag, title, code, source, highlight=None, annotations=None, notes=None, size=20, tagcolor=CYAN, lh=None, wide=False):
        """code: str. highlight: list of 0-based line idx to emphasise (others dim). annotations: list[(text, color)]."""
        s = self._blank(); self._chrome(s, tag, title, tagcolor)
        lines = code.rstrip("\n").split("\n"); lh = lh or size * 1.55
        top = 1.62; px, pw = 0.6, (12.13 if wide else 7.75); ph = max(len(lines) * lh / 72 + 0.7, 2.2)
        self.rect(s, px, top, pw, ph, fill=CODE_BG, line=NAVY_3, radius=0.025)
        for i, c in enumerate(("FF5F56", "FFBD2E", "27C93F")):
            o = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(px + 0.22 + i * 0.26), Inches(top + 0.17), Inches(0.14), Inches(0.14))
            o.fill.solid(); o.fill.fore_color.rgb = rgb(c); o.line.fill.background(); o.shadow.inherit = False
        self.text(s, px + 1.1, top + 0.12, pw - 1.3, 0.25, source, size=11, color="8B949E", align="r", font=FONT_CODE)
        cy = top + 0.55
        if highlight is not None:
            for i in highlight:
                self.rect(s, px + 0.12, cy + i * lh / 72 + 0.035, pw - 0.24, lh / 72 - 0.02, fill="1F3B7A", line=CYAN, radius=0.12, lw=1)
        # line numbers
        self.text(s, px + 0.2, cy, 0.4, len(lines) * lh / 72, [[(str(i + 1), {"color": "6E7681" if (highlight is None or i not in highlight) else CYAN})] for i in range(len(lines))],
                  size=size - 3, font=FONT_CODE, align="r", spacing=lh)
        # tokens -> per-line runs
        per = [[] for _ in lines]; li = 0
        for tok, val in lex(code.rstrip("\n"), PythonLexer()):
            col = CODE_FG
            if val.strip() in (".", ",", ":", "(", ")", "[", "]"): per_col = CODE_FG
            for k in ([] if val.strip() == "." else sorted(CODE_COLORS, key=len, reverse=True)):
                if str(tok).endswith(k) or ("." + k + ".") in str(tok) or str(tok).startswith("Token." + k):
                    col = CODE_COLORS[k]; break
            parts = val.split("\n")
            for j, part in enumerate(parts):
                if j > 0: li += 1
                if part and li < len(per): per[li].append((part, col))
        paras = []
        for i, runs in enumerate(per):
            dim = highlight is not None and i not in highlight
            paras.append([(t, {"color": blend(c, CODE_BG, 0.38) if dim else c}) for t, c in runs] or [(" ", {})])
        self.text(s, px + 0.75, cy, pw - 0.95, len(lines) * lh / 72, paras, size=size, font=FONT_CODE, spacing=lh)
        # annotation cards
        anns = annotations or []
        if wide and anns:
            gap = 0.2; aw = (12.13 - gap * (len(anns) - 1)) / len(anns); ay = top + ph + 0.22; h = 0.3 + 0.27 * (max(len(t) for t, _ in anns) // max(int(aw * 7.2), 20) + 1)
            for i, (text, col) in enumerate(anns):
                ax = 0.6 + i * (aw + gap)
                self.rect(s, ax, ay, aw, h, fill=NAVY_2, line=col, radius=0.08, lw=1.5); self.rect(s, ax, ay + 0.1, 0.07, h - 0.2, fill=col, radius=0.5)
                self.text(s, ax + 0.25, ay + 0.1, aw - 0.4, h - 0.15, text, size=14, color=INK)
            if ay + h > 6.95: self.warnings.append(f"slide {len(self.slides)}: wide code + notes run to y={ay+h:.2f}in")
            return self.done(s, notes)
        ax, aw = 8.65, 4.08; ay = top
        for text, col in anns:
            h = 0.28 + 0.27 * (len(text) // 34 + 1)
            self.rect(s, ax, ay, aw, h, fill=NAVY_2, line=col, radius=0.08, lw=1.5)
            self.rect(s, ax, ay + 0.1, 0.07, h - 0.2, fill=col, radius=0.5)
            self.text(s, ax + 0.25, ay + 0.1, aw - 0.4, h - 0.15, text, size=15, color=INK)
            ay += h + 0.16
        return self.done(s, notes)

    def output_slide(self, tag, title, command, output, bullets, source, notes=None):
        s = self._blank(); self._chrome(s, tag, title, GREEN)
        import math
        lines = output.rstrip("\n").split("\n"); pw = 7.75
        for size, lh in ((14, 22), (13, 20), (12, 18), (11, 16.5), (10, 15)):
            cpl = int((pw - 0.5) * 72 / (size * 0.602))
            nl = 1 + sum(max(1, math.ceil(len(l) / cpl)) for l in lines)
            if nl * lh / 72 + 1.0 <= 5.3: break
        else: self.warnings.append(f"slide {len(self.slides)}: terminal output too long ({nl} wrapped lines)")
        top = 1.62; ph = nl * lh / 72 + 1.0
        self.rect(s, 0.6, top, pw, ph, fill="05080F", line=GREEN, radius=0.025)
        self.text(s, 0.85, top + 0.15, pw - 0.5, 0.3, "● captured from a real run  ·  " + source, size=11, color=GREEN, font=FONT_CODE)
        paras = [[("$ ", {"color": GREEN}), (command, {"color": WHITE})]] + [[(l, {"color": "C9D1D9"})] for l in lines]
        self.text(s, 0.85, top + 0.55, pw - 0.5, ph - 0.6, paras, size=size, font=FONT_CODE, spacing=lh)
        ay = top
        for t, col in bullets:
            h = 0.28 + 0.27 * (len(t) // 34 + 1)
            self.rect(s, 8.65, ay, 4.08, h, fill=NAVY_2, line=col, radius=0.08)
            self.rect(s, 8.65, ay + 0.1, 0.07, h - 0.2, fill=col, radius=0.5)
            self.text(s, 8.9, ay + 0.1, 3.7, h - 0.15, t, size=15); ay += h + 0.16
        return self.done(s, notes)

    def concept_slide(self, tag, title, bullets, img=None, img_w=None, img_h=None, notes=None, tagcolor=CYAN, photo=None):
        s = self._blank(); self._chrome(s, tag, title, tagcolor)
        if img:
            k = min(6.0 / img_w, (3.2 if photo else 5.2) / img_h); w, h = img_w * k, img_h * k; x = 12.73 - w
            self.rect(s, x - 0.04, 1.55 - 0.04, w + 0.08, h + 0.08, fill=None, line=NAVY_3, radius=0.02)
            self.picture(s, img, x, 1.55, w=w, h=h)
            if photo:
                py = 1.55 + h + 0.22; self.photo(s, photo, 12.73 - 6.0, py, 6.0, min(2.0, 6.62 - py))
            bw = 5.35 if not photo else 5.9
        elif photo:
            self.photo(s, photo, 12.73 - 5.4, 1.55, 5.4, 4.9); bw = 6.1
        else: bw = 12.13
        import math
        def _layout(size):
            y = 1.65; hs = []
            for b in bullets:
                t = b if isinstance(b, str) else b[0]; lines = max(1, math.ceil(len(t) * size * 0.55 / 72 / (bw - 0.55))); hs.append(lines * size * 1.25 / 72 + 0.3)
            return hs, 1.65 + sum(hs) + 0.2 * len(hs)
        size = 24 if not img else 22
        while _layout(size)[1] > 6.9 and size > 15: size -= 1
        y = 1.65; gap = 0.2
        for b in bullets:
            t, col = (b, CYAN) if isinstance(b, str) else b
            import math
            lines = max(1, math.ceil(len(t) * size * 0.55 / 72 / (bw - 0.55))); h = lines * size * 1.25 / 72 + 0.3
            self.rect(s, 0.6, y, bw, h, fill=NAVY_2, line=None, radius=0.1); self.rect(s, 0.6, y + 0.12, 0.07, h - 0.24, fill=col, radius=0.5)
            self.text(s, 0.9, y + 0.15, bw - 0.5, h - 0.2, t, size=size); y += h + gap
        if y > 6.95: self.warnings.append(f"slide {len(self.slides)}: bullets run to y={y:.2f}in")
        return self.done(s, notes)

    def mistakes_slide(self, tag, title, pairs, notes=None):
        s = self._blank(); self._chrome(s, tag, title, RED); y = 1.65
        for wrong, right in pairs:
            self.rect(s, 0.6, y, 5.85, 1.45, fill="FDECEC", line=RED, radius=0.08); self.text(s, 0.85, y + 0.14, 0.4, 0.4, "✗", size=26, color=RED, bold=True)
            self.text(s, 1.3, y + 0.17, 4.95, 1.2, wrong, size=17); self.text(s, 6.5, y + 0.45, 0.4, 0.5, "→", size=26, color=MUTED, align="c")
            self.rect(s, 6.88, y, 5.85, 1.45, fill="E8F6EE", line=GREEN, radius=0.08); self.text(s, 7.13, y + 0.14, 0.4, 0.4, "✓", size=26, color=GREEN, bold=True)
            self.text(s, 7.58, y + 0.17, 4.95, 1.2, right, size=17); y += 1.65
        return self.done(s, notes)

    def debug_slide(self, tag, title, symptom, cause, fix, notes=None):
        s = self._blank(); self._chrome(s, tag, title, AMBER); y = 1.62
        for lab, body, col, mono, h in (("SYMPTOM", symptom, RED, True, 1.75), ("CAUSE", cause, AMBER, False, 1.55), ("FIX", fix, GREEN, True, 1.75)):
            self.rect(s, 0.6, y, 12.13, h, fill=NAVY_2, line=col, radius=0.05); self.rect(s, 0.6, y, 1.75, h, fill=col, radius=0.05)
            self.text(s, 0.6, y, 1.75, h, lab, size=15, color=NAVY, bold=True, align="c", anchor="m")
            self.text(s, 2.6, y + 0.15, 9.95, h - 0.25, body, size=16 if mono else 19, font=FONT_CODE if mono else FONT_TEXT, color="E6EDF3", anchor="m"); y += h + 0.15
        return self.done(s, notes)

    def quiz_slide(self, tag, title, qs, notes=None):
        s = self._blank(); self._chrome(s, tag, title, AMBER); y = 1.6; h = 5.25 / len(qs) - 0.14
        for i, (q, opts) in enumerate(qs, 1):
            self.rect(s, 0.6, y, 12.13, h, fill=NAVY_2, line=NAVY_3, radius=0.06)
            self.rect(s, 0.8, y + 0.2, 0.55, 0.55, fill=AMBER, radius=0.5); self.text(s, 0.8, y + 0.2, 0.55, 0.55, str(i), size=20, color=NAVY, bold=True, align="c", anchor="m")
            self.text(s, 1.6, y + 0.14, 10.9, 0.75, q, size=19, bold=True)
            self.text(s, 1.6, y + 0.12 + (0.62 if len(q) < 95 else 0.95), 10.9, h - 0.7, "     ".join(f"{'ABCD'[j]}) {o}" for j, o in enumerate(opts)), size=15.5, color=MUTED)
            y += h + 0.14
        return self.done(s, notes)

    def challenge_slide(self, tag, title, task, hint, file, notes=None):
        s = self._blank(); self._chrome(s, tag, title, GREEN)
        self.rect(s, 0.6, 1.65, 12.13, 2.7, fill=NAVY_2, line=GREEN, radius=0.04); self.text(s, 0.95, 1.9, 4, 0.4, "YOUR TURN", size=15, color=GREEN, bold=True)
        self.text(s, 0.95, 2.35, 11.4, 1.9, task, size=24)
        self.rect(s, 0.6, 4.6, 7.4, 1.9, fill=NAVY_2, line=AMBER, radius=0.05); self.text(s, 0.9, 4.78, 6.8, 0.3, "HINT", size=13, color=AMBER, bold=True); self.text(s, 0.9, 5.15, 6.9, 1.3, hint, size=17)
        self.rect(s, 8.3, 4.6, 4.43, 1.9, fill=CODE_BG, line=NAVY_3, radius=0.05); self.text(s, 8.55, 4.78, 3.9, 0.3, "STARTER FILE", size=13, color=CYAN, bold=True); self.text(s, 8.55, 5.2, 4.0, 1.2, file, size=14, font=FONT_CODE, color=CODE_FG)
        return self.done(s, notes)

    def lab_slide(self, tag, title, goals, files, success, notes=None):
        s = self._blank(); self._chrome(s, tag, title, CYAN)
        for i, (head, items, col, mono) in enumerate((("GOALS", goals, CYAN, False), ("FILES", files, BLUE, True), ("YOU'RE DONE WHEN", success, GREEN, False))):
            x = 0.6 + i * 4.1; self.rect(s, x, 1.65, 3.93, 5.1, fill=NAVY_2, line=col, radius=0.04); self.text(s, x + 0.3, 1.85, 3.4, 0.3, head, size=14, color=col, bold=True)
            self.text(s, x + 0.3, 2.35, 3.4, 4.3, [[(("• " if not mono else "") + t, {})] for t in items], size=15 if mono else 17.5, font=FONT_CODE if mono else FONT_TEXT, spacing=(22 if mono else 27))
        return self.done(s, notes)

    def recap_slide(self, tag, title, bullets, nxt, notes=None):
        s = self._blank(); self._chrome(s, tag, title, GREEN); y = 1.65
        for b in bullets:
            self.rect(s, 0.6, y, 7.6, 0.82, fill=NAVY_2, radius=0.12); self.text(s, 0.85, y + 0.12, 0.5, 0.5, "✓", size=22, color=GREEN, bold=True)
            self.text(s, 1.4, y + 0.14, 6.6, 0.65, b, size=18.5, anchor="m"); y += 0.97
        self.rect(s, 8.5, 1.65, 4.23, 3.2, fill=NAVY_2, line=CYAN, radius=0.05); self.text(s, 8.8, 1.85, 3.6, 0.3, "NEXT UP", size=14, color=CYAN, bold=True); self.text(s, 8.8, 2.3, 3.7, 2.4, nxt, size=21, bold=True)
        return self.done(s, notes)

    def save(self, path): self.prs.save(str(path))

def snippet(path, name):
    src = pathlib.Path(path).read_text().splitlines(); out = []; on = False
    for l in src:
        if f"[start:{name}]" in l: on = True; continue
        if f"[end:{name}]" in l: break
        if on: out.append(l)
    assert out, f"snippet {name} not found in {path}"
    return "\n".join(out)
