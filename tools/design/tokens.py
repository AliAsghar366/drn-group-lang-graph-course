"""Course-wide design tokens. One source of truth for every deck, diagram and handbook."""
NAVY      = "FFFFFF"   # slide background (white theme)
NAVY_2    = "F1F5FB"   # cards / panels
NAVY_3    = "D3DBE8"   # borders / rules
BLUE      = "2F6BFF"   # electric blue
CYAN      = "0A8BB5"   # primary accent (darkened for white)
WHITE     = "FFFFFF"
INK       = "0B1530"   # body text on white
MUTED     = "5B6B8C"   # secondary text
AMBER     = "D97706"   # highlight / warning
GREEN     = "15803D"   # success / output
RED       = "DC2626"   # error / mistakes
VIOLET    = "7C3AED"   # state / memory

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
