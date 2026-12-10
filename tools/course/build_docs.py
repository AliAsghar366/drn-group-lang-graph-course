"""Build handbooks, assessments and guides: markdown -> HTML -> PDF (Chromium). Usage: python tools/course/build_docs.py"""
import sys, pathlib, importlib, subprocess, os, html, textwrap
R = pathlib.Path(__file__).resolve().parents[2]; sys.path[:0] = [str(R), str(R / "tools/design"), str(R / "tools/course")]
import markdown
from pygments.formatters import HtmlFormatter
from pptx_theme import snippet
from dsl import flat
OUT = R / "handbooks"; ASM = R / "assessments"; BUILD = R / "build"; DOCS = R / "docs"
for p in (OUT, ASM, BUILD): p.mkdir(exist_ok=True)
DIRS = {i: f"day_0{i}" for i in range(1, 7)}; DIRS[7] = "day_07_capstone"
HERO = {i: R / f"assets/png/D{i}-00_hero.png" for i in range(1, 8)}
CSS = """
@page { size: A4; }
body { font-family: Inter, 'DejaVu Sans', sans-serif; color: #1b2440; font-size: 10.5pt; line-height: 1.5; }
h1 { color: #0B1530; font-size: 24pt; border-bottom: 4px solid #00D4FF; padding-bottom: 6px; margin-top: 0; page-break-before: always; }
h1.first { page-break-before: avoid; }
h2 { color: #2F6BFF; font-size: 15pt; margin-top: 22px; } h3 { color: #0B1530; font-size: 12pt; }
table { border-collapse: collapse; width: 100%; margin: 10px 0; font-size: 9.5pt; page-break-inside: auto; } tr { page-break-inside: avoid; }
th { background: #0B1530; color: #fff; text-align: left; padding: 6px 8px; } td { border: 1px solid #d5dcf0; padding: 5px 8px; vertical-align: top; } tr:nth-child(even) td { background: #f4f7ff; }
code { font-family: 'DejaVu Sans Mono', monospace; font-size: 9pt; background: #eef2ff; padding: 1px 4px; border-radius: 3px; }
pre { background: #0D1117; color: #e6edf3; padding: 10px 12px; border-radius: 6px; font-size: 8.8pt; line-height: 1.4; overflow: hidden; white-space: pre-wrap; page-break-inside: avoid; }
pre code { background: none; color: inherit; padding: 0; font-size: 8.8pt; }
.codehilite { background: #0D1117; border-radius: 6px; margin: 8px 0; } .codehilite pre { margin: 0; }
blockquote { border-left: 4px solid #00D4FF; background: #eefaff; margin: 10px 0; padding: 6px 14px; color: #0B1530; }
img.hero { width: 100%; border-radius: 8px; margin: 6px 0 14px; }
.cover { height: 235mm; display: flex; flex-direction: column; justify-content: center; background: linear-gradient(135deg,#0B1530,#12204A); color: #fff; padding: 0 24px; border-radius: 10px; }
.cover h1 { color: #fff; border: 0; font-size: 34pt; page-break-before: avoid; } .cover p { color: #9FB3D9; font-size: 13pt; } .cover .accent { color: #00D4FF; font-weight: 700; letter-spacing: 2px; }
.pill { display:inline-block; background:#00D4FF22; color:#0B1530; border:1px solid #00D4FF; border-radius:10px; padding:0 8px; font-size:8.5pt; }
""" + HtmlFormatter(style="monokai", cssclass="codehilite").get_style_defs(".codehilite")

def md(text): return markdown.markdown(text, extensions=["tables", "fenced_code", "codehilite", "sane_lists"], extension_configs={"codehilite": {"css_class": "codehilite", "guess_lang": False}})
def page(title, body_md, cover_sub, name):
    cover = f'<div class="cover"><div class="accent">LANGGRAPH MASTERCLASS</div><h1>{html.escape(title)}</h1><p>{html.escape(cover_sub)}</p><p>Engineering Intelligent Agentic Systems · 7 days · 21 hours · Python · LangGraph 1.2</p></div>'
    h = f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{CSS}</style></head><body>{cover}{md(body_md)}</body></html>"
    hp = BUILD / f"{name}.html"; hp.write_text(h)
    out = OUT / f"{name}.pdf" if name in ("Instructor_Handbook", "Student_Handbook", "Course_Overview") else (DOCS if name in ("Setup_Guide", "Technical_Reference") else ASM) / f"{name}.pdf"
    if os.environ.get("PDF_ENGINE") == "weasyprint":      # alternative when Playwright's Chromium is unavailable
        import weasyprint
        page_css = ("@page { size: A4; margin: 18mm 16mm; @bottom-center { content: 'LangGraph Masterclass · ' counter(page) ' / ' counter(pages);"
                    " font-size: 8px; color: #667; font-family: Inter, sans-serif; } }")
        weasyprint.HTML(filename=str(hp)).write_pdf(str(out), stylesheets=[weasyprint.CSS(string=page_css)]); return out
    env = dict(os.environ, NODE_PATH=subprocess.check_output(["npm", "root", "-g"], text=True).strip())
    subprocess.run(["node", str(R / "tools/course/html2pdf.js"), str(hp), str(out)], check=True, env=env); return out

def day(n): return importlib.import_module(f"content.day{n:02d}"), importlib.import_module(f"content.meta.day{n:02d}")
def slides(n): return flat(day(n)[0].DAY["slides"])
def hero(n):
    import json
    from PIL import Image
    ph = R / f"assets/photos/T{n}.jpg"; man = json.loads((R / "assets/photos/manifest.json").read_text()).get(f"T{n}")
    if ph.exists() and man:
        out = R / "build/crops" / f"hero_{n}.jpg"; out.parent.mkdir(parents=True, exist_ok=True)
        im = Image.open(ph).convert("RGB"); tw, th = 1600, 560; k = max(tw / im.width, th / im.height); im = im.resize((round(im.width * k), round(im.height * k)))
        l, t = (im.width - tw) // 2, (im.height - th) // 2; im.crop((l, t, l + tw, t + th)).save(out, quality=88)
        au = " ".join(man["author"].split())[:60]
        return f'<img class="hero" src="file://{out}"/>\n\n<p style="font-size:8pt;color:#667;text-align:right;margin:-10px 0 10px">Photo: {au} · {man["license"]} · Wikimedia Commons</p>\n\n'
    return f'<img class="hero" src="file://{HERO[n]}"/>\n\n'
def code_of(n, ref):
    f, name = ref.split(":", 1); lab = R / "langgraph_masterclass" / DIRS[n]; rng = None
    if "[" in name: name, r_ = name.rstrip("]").split("["); a, b = r_.split(":"); rng = (int(a or 0), int(b) if b else None)
    p = next(c for c in (lab / "labs" / f, lab / f, lab / "research_system" / f) if c.exists()); s = snippet(p, name)
    if rng: s = "\n".join(s.split("\n")[rng[0]:rng[1]])
    return textwrap.dedent(s)
def table(rows, head): return "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n" + "\n".join("| " + " | ".join(str(c).replace("|", "\\|").replace("\n", " ") for c in r) + " |" for r in rows) + "\n"
def clean(t): return (t or "").replace("\n", " ")

# ------------------------------------------------------------------ instructor handbook
def instructor():
    L = ["# Instructor Handbook\n", open(R / "content/docs_instructor_intro.md").read()]
    for n in range(1, 8):
        mod, (m) = day(n); M = m.M; S = slides(n)
        L += [f"\n# Day {n} — {M['title']}\n", hero(n), f"**Prerequisites:** {M['prereq']}\n", "## Learning objectives\n", "\n".join(f"- {o}" for o in M["objectives"]), "\n## Time plan (180 min)\n", table(M["minutes"], ["Segment", "Minutes"]),
              "\n## Lab facilitation\n", "Labs: " + ", ".join(f"`{x}`" for x in M["labs"]) + f". Run `pytest {DIRS[n]} -q` before class. Solutions: `instructor/solutions/` (don't share early). Assignment: {M['assignment']}\n",
              "\n## Common misconceptions\n", table(M["misconceptions"], ["Misconception", "Reality"]), "\n## Troubleshooting\n", table(M["troubleshooting"], ["Symptom", "Fix"]), f"\n## Slide-by-slide teaching script ({len(S)} slides)\n"]
        rows = []
        for i, s in enumerate(S, 1):
            rows.append((i, s.get("tag", "Title"), s.get("title", s.get("kicker", "")).replace("\n", " "), clean(s.get("notes"))))
        L.append(table(rows, ["#", "Type", "Slide", "Say / do"]))
        L.append(f"\n## Quiz & answers\nSee **Quiz_Answer_Key.pdf** (Day {n}). Review the debugging and code-comprehension items together after the lab.\n")
    L.append(open(R / "content/docs_instructor_outro.md").read()); return page("Instructor Handbook", "\n".join(L), "Teaching guide, scripts, timing, answers and grading", "Instructor_Handbook")

# ------------------------------------------------------------------ student handbook
def student():
    L = [open(R / "content/docs_student_intro.md").read()]
    for n in range(1, 8):
        mod, m = day(n); M = m.M; S = slides(n)
        L += [f"\n# Day {n} — {M['title']}\n", hero(n), "## What you will learn\n", "\n".join(f"- {o}" for o in M["objectives"]), "\n## Key ideas\n"]
        for s in S:
            if s["kind"] == "concept": L.append(f"**{s['title']}**\n\n" + "\n".join(f"- {b[0] if isinstance(b, tuple) else b}" for b in s["bullets"]) + "\n")
            elif s["kind"] == "img" and s.get("caption") and s["tag"] not in ("Today's map",): L.append(f"- **{s['title']}** — {s['caption']}")
        L.append("\n## Code you will write\n")
        seen = 0
        for s in S:
            if s["kind"] == "code" and seen < 5 and s["tag"] not in ("Walkthrough 2 of 3", "Walkthrough 3 of 3") and not s["tag"].startswith("Walkthrough"):
                L.append(f"**{s['title']}** — `{s['ref'].split('[')[0]}`\n\n```python\n{code_of(n, s['ref'])}\n```\n"); seen += 1
        for s in S:
            if s["kind"] == "mistakes": L += ["\n## Common mistakes\n", table([(a, b) for a, b in s["pairs"]], ["Instead of…", "Do this"])]
            if s["kind"] == "debug": L += [f"\n## Debugging recipe: {s['title']}\n", f"- **Symptom:** `{s['symptom']}`", f"- **Cause:** {s['cause']}", f"- **Fix:**\n\n```python\n{s['fix']}\n```\n"]
        L += ["\n## Glossary\n", table(M["glossary"], ["Term", "Meaning"]), f"\n## Lab & assignment\nLabs: " + ", ".join(f"`{x}`" for x in M["labs"]) + f"\n\n**Assignment:** {M['assignment']}\n", "\n## Troubleshooting\n", table(M["troubleshooting"], ["Symptom", "Fix"]), "\n## Self-check\nTry the daily quiz in **Quizzes_Student.pdf** before looking at anything else.\n"]
    L.append(open(R / "content/docs_student_outro.md").read()); return page("Student Handbook", "\n".join(L), "Your companion for all seven days", "Student_Handbook")

# ------------------------------------------------------------------ quizzes
def quizzes(answers):
    L = ["# Daily Quizzes — " + ("Answer Key & Rubrics" if answers else "Student Copy") + "\n", "Each quiz: multiple choice (1 pt each), short answer (3 pts each), 1 code comprehension (4 pts), 1 debugging (4 pts), 1 practical assignment (10 pts). Each day shows its total. Daily quizzes together are 20 % of the course grade in a graded course; in a workshop they are ungraded checks.\n"]
    if answers: L += ["Marking guide: MCQ 1 pt each; short answer 3 pts each (1.5 per rubric point listed); code comprehension 4; debugging 4 (2 diagnosis + 2 fix); practical 10 pts using the rubric shown.\n"]
    for n in range(1, 8):
        m = day(n)[1]; M, Q = m.M, m.Q
        L.append(f"\n# Day {n} Quiz — {M['title']}\n")
        L.append(f"Total: {len(Q['mcq']) + 3 * len(Q['short']) + 18} points.\n")
        L.append(f"## Part A — Multiple choice ({len(Q['mcq'])} pts)\n")
        for i, (q, opts, a, why) in enumerate(Q["mcq"], 1):
            L.append(f"**{i}.** {q}\n\n" + "\n".join(f"- {'ABCD'[j]}) {o}" + (" ✅" if answers and j == a else "") for j, o in enumerate(opts)) + (f"\n\n*Why:* {why}\n" if answers else "\n"))
        L.append(f"## Part B — Short answer ({3 * len(Q['short'])} pts)\n")
        for i, (q, a, rub) in enumerate(Q["short"], 1):
            L.append(f"**{i}.** {q}\n" + (f"\n> **Model answer:** {a}\n>\n> **Rubric (1.5 pts each):** " + "; ".join(rub) + "\n" if answers else "\n_Your answer:_\n\n\n"))
        L.append("## Part C — Code comprehension (4 pts)\n"); c = Q["code"]
        L.append(f"```python\n{c['code']}\n```\n\n{c['q']}\n" + (f"\n> **Answer:** {c['a']}\n" if answers else "\n\n\n"))
        L.append("## Part D — Debugging (4 pts)\n"); d = Q["debug"]
        L.append(f"```python\n{d['code']}\n```\n\n{d['q']}\n" + (f"\n> **Answer:** {d['a']}\n" if answers else "\n\n\n"))
        L.append("## Part E — Practical assignment (10 pts)\n"); p = Q["practical"]
        L.append(f"{p['task']}\n")
        if answers: L.append(table(p["rubric"], ["Criterion", "Points"]))
        else: L.append(f"*Assignment brief for this day:* {M['assignment']}\n")
    return page("Daily Quizzes" if not answers else "Quiz Answer Key", "\n".join(L), "Quizzes, answers and rubrics" if answers else "Student copy — no answers", "Quiz_Answer_Key" if answers else "Quizzes_Student")

if __name__ == "__main__":
    which = sys.argv[1:] or ["overview", "instructor", "student", "quizzes", "capstone", "guides"]
    if "overview" in which: print(page("Course Overview", open(R / "content/docs_overview.md").read(), "What you will learn, how it works, how you are assessed", "Course_Overview"))
    if "instructor" in which: print(instructor())
    if "student" in which: print(student())
    if "quizzes" in which: print(quizzes(False)); print(quizzes(True))
    if "capstone" in which: print(page("Final Capstone Assessment", open(R / "content/docs_capstone_assessment.md").read(), "Brief, deliverables, rubric and grading", "Final_Capstone_Assessment"))
    if "guides" in which:
        print(page("Setup & Installation Guide", open(DOCS / "SETUP_GUIDE.md").read(), "Install, verify, troubleshoot", "Setup_Guide")); print(page("Technical Reference", open(DOCS / "TECHNICAL_REFERENCE.md").read(), "API cheat sheet for the course", "Technical_Reference"))
