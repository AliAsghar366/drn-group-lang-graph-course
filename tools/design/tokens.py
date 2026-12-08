"""Course-wide design tokens. One source of truth for every deck, diagram and handbook."""
NAVY      = "0B1530"   # slide background
NAVY_2    = "12204A"   # panels
NAVY_3    = "1B2E63"   # raised panels / borders
BLUE      = "2F6BFF"   # electric blue
CYAN      = "00D4FF"   # primary accent
WHITE     = "FFFFFF"
MUTED     = "9FB3D9"   # secondary text
AMBER     = "FFC857"   # highlight / warning
GREEN     = "3DDC97"   # success / output
RED       = "FF6B6B"   # error / mistakes
VIOLET    = "A78BFA"   # state / memory

CODE_BG   = "0D1117"
CODE_FG   = "E6EDF3"
CODE_COLORS = {          # pygments token -> hex
    "Keyword": "FF7B72", "Name.Function": "D2A8FF", "Name.Class": "FFA657",
    "Literal.String": "A5D6FF", "Literal.Number": "79C0FF", "Name.Builtin": "79C0FF",
    "Comment": "8B949E", "Operator": "FF7B72", "Name.Decorator": "FFA657",
}
FONT_TEXT = "Inter"
FONT_CODE = "DejaVu Sans Mono"
SLIDE_W, SLIDE_H = 13.333, 7.5   # inches, 16:9
