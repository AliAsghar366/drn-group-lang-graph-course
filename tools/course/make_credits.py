"""Write assets/photos/CREDITS.md from manifest.json (only photos actually downloaded)."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parents[2]; P = R / "assets/photos"; m = json.loads((P / "manifest.json").read_text())
L = ["# Photo credits", "", "Real photographs used in the slide decks. All are from Wikimedia Commons and are public domain, CC0, or CC BY / CC BY-SA with the attribution below.",
     "Photos are *analogies* (a real-world picture of the idea). They are not screenshots of the software. Each slide shows a short credit line; the speaker notes carry the full source.", "",
     "| Slide key | File | Author | Licence | Source |", "|---|---|---|---|---|"]
for k, d in sorted(m.items()):
    L.append(f"| {k} | {d['title'].replace('File:','')} | {d['author'].replace('|',' ')} | {d['license']} | <{d['page']}> |")
L += ["", "CC BY-SA photos remain under their own licence; the course material itself is not relicensed by their inclusion.", ""]
(P / "CREDITS.md").write_text("\n".join(L)); print(len(m), "credits")
