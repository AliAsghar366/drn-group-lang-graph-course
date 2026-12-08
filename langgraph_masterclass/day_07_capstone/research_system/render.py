"""Report rendering. Retrieved evidence and model-generated analysis are ALWAYS rendered in separate, labelled sections."""

def render_report(s: dict) -> str:
    ev = [e for e in s["evidence"] if not e.get("suspicious")]
    lines = [f"# Research report: {s['question']}", "", f"> QA status: **{s['qa']}**  ·  revisions: {s['revisions']}", "",
             "## 1. Retrieved evidence (verbatim from sources)", ""]
    for e in ev:
        lines += [f"- **[{e['id']}]** {e['title']} — *{e['source']}* — <{e['url']}> (retrieved {e['retrieved_at']})",
                  f"  > {e['quote'][:300]}{'…' if len(e['quote']) > 300 else ''}"]
    lines += ["", "## 2. Model-generated analysis (NOT evidence — each claim cites evidence ids)", ""]
    for c in s["verified"]:
        mark = "✔ grounded" if c["grounded"] else "⚠ weakly grounded"
        lines.append(f"- {c['text']} {''.join(f'[{i}]' for i in c['evidence_ids'])}  _({mark}, overlap {c['overlap']})_")
    lines += ["", "## 3. Quality assurance", "", f"- {s['qa']}"]
    if s["errors"]: lines += [f"- source problems: {', '.join(s['errors'])}"]
    excluded = [e for e in s["evidence"] if e.get("suspicious")]
    lines += ["", "## 4. Excluded sources", ""]
    lines += [f"- {e['title']} <{e['url']}> — flagged as possible prompt injection, not used" for e in excluded] or ["- none"]
    return "\n".join(lines)
