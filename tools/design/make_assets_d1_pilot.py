import sys, math, random, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from svgkit import *
OUT = pathlib.Path(__file__).resolve().parents[2] / "assets" / "src"; OUT.mkdir(parents=True, exist_ok=True)

def hero():  # D1-00 — glowing graph network, right-weighted so title text fits left
    W, H = 1920, 1080
    s = header(W, H) + grid(W, H, 60, 0.05)
    random.seed(7)
    pts = [(1180,230),(1480,170),(1720,330),(1350,420),(1620,560),(1250,640),(1500,800),(1760,780),(1100,860),(1420,990)]
    edges = [(0,1),(1,2),(0,3),(3,2),(3,4),(2,4),(3,5),(5,6),(4,6),(6,7),(5,8),(6,9),(8,9)]
    for a,b in edges:
        (x1,y1),(x2,y2) = pts[a],pts[b]
        s += f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#{CYAN}" stroke-opacity="0.45" stroke-width="3"/>'
    for i,(x,y) in enumerate(pts):
        r = 26 if i in (0,6,2) else 17
        col = CYAN if i % 2 == 0 else BLUE
        s += f'<circle cx="{x}" cy="{y}" r="{r+16}" fill="#{col}" fill-opacity="0.10"/><circle cx="{x}" cy="{y}" r="{r}" fill="#{NAVY_2}" stroke="#{col}" stroke-width="4" filter="url(#glow)"/>'
    # state packet travelling an edge
    s += f'<rect x="1294" y="287" width="34" height="22" rx="6" fill="#{AMBER}" filter="url(#glow)"/>'
    s += text(1140, 130, "START", 26, CYAN, weight=800) + text(1500, 905, "END", 26, GREEN, weight=800)
    return s + footer()

def chain_vs_graph():  # D1-02
    W, H = 1500, 720
    s = header(W, H) + grid(W, H, 48, 0.04)
    s += panel(30, 30, 640, 660, "Chain: one straight line", "muted")
    ys = 210
    for i, (lab, k) in enumerate([("Prompt","muted"),("LLM","muted"),("Parse","muted"),("Answer","muted")]):
        s += node(150, 150 + i*115 + 20, lab, 170, 60, k)
        if i < 3: s += arrow(150, 150 + i*115 + 52, 150, 150 + (i+1)*115 + 20 - 32, "muted")
    s += text(330, 250, "✗ no branching", 22, RED, anchor="start", weight=700)
    s += text(330, 310, "✗ no retry loop", 22, RED, anchor="start", weight=700)
    s += text(330, 370, "✗ no human pause", 22, RED, anchor="start", weight=700)
    s += text(330, 430, "✗ state is implicit", 22, RED, anchor="start", weight=700)
    s += panel(710, 30, 760, 660, "Graph: paths, loops, pauses", "cyan")
    P = {"start":(790,150),"plan":(920,150),"tools":(1130,150),"review":(1130,330),"human":(1330,330),"end":(1330,520),"retry":(920,330)}
    s += pill(790,150,"START",100,38,"green") 
    s += node(970,150,"Plan",150,58,"cyan") + node(1260,150,"Use tool",170,58,"blue")
    s += node(1260,330,"Review",170,58,"violet") + node(930,330,"Revise",150,58,"amber") + node(1260,520,"Human OK",170,58,"amber")
    s += pill(930,520,"END",100,38,"green")
    s += arrow(840,150,895,150) + arrow(1045,150,1175,150)
    s += arrow(1260,180,1260,300) + arrow(1175,330,1005,330, "amber") + arrow(930,300,970,182,"amber",curve=-40)
    s += arrow(1260,360,1260,490) + arrow(1175,520,985,520)
    s += text(1110,312,"fails QA",18,AMBER) + text(1352,430,"passes",18,CYAN,anchor="start") 
    s += text(1090,590,"Conditional edges · cycles · state · human review",22,MUTED,weight=600)
    return s + footer()

def conveyor():  # I1-03 — workers & belts
    W, H = 1400, 640
    s = header(W, H) + grid(W, H, 48, 0.04)
    stations = [(260,"clean","trim spaces"),(700,"shout","UPPERCASE + !"),]
    # belts
    for x1,x2 in [(40,170),(350,610),(790,1360)]:
        s += f'<rect x="{x1}" y="400" width="{x2-x1}" height="26" rx="13" fill="#{NAVY_3}" stroke="#{MUTED}" stroke-width="2"/>'
        for xx in range(x1+22, x2-10, 38): s += f'<line x1="{xx}" y1="404" x2="{xx-12}" y2="422" stroke="#{MUTED}" stroke-opacity="0.5" stroke-width="3"/>'
        s += arrow(x1+14, 456, x2-14, 456, "cyan", width=3)
    for cx,name,sub in stations:
        s += f'<rect x="{cx-90}" y="190" width="180" height="210" rx="18" fill="#{NAVY_2}" stroke="#{CYAN}" stroke-width="3" filter="url(#glow)"/>'
        s += f'<circle cx="{cx}" cy="245" r="26" fill="none" stroke="#{CYAN}" stroke-width="4"/><circle cx="{cx-9}" cy="239" r="4" fill="#{CYAN}"/><circle cx="{cx+9}" cy="239" r="4" fill="#{CYAN}"/><path d="M{cx-11},{255} Q{cx},{265} {cx+11},{255}" stroke="#{CYAN}" stroke-width="3" fill="none"/>'
        s += text(cx,320,name,28,WHITE,weight=800,mono=True) + text(cx,355,sub,18,MUTED)
    # state packets
    def packet(x,y,t,col,w=150): return f'<rect x="{x}" y="{y}" width="{w}" height="46" rx="10" fill="#{col}" fill-opacity="0.18" stroke="#{col}" stroke-width="2.5"/>' + text(x+w/2,y+30,t,18,col,weight=700,mono=True)
    s += packet(30, 330, "' hello '", AMBER, 130) + packet(396, 330, "'hello'", AMBER) + packet(1010, 330, "'HELLO!'", GREEN)
    s += pill(105,520,"START",100,38,"green") + pill(1290,520,"END",100,38,"green")
    s += text(700,596,"The packet on the belt is the state — each worker returns only what it changed.",23,MUTED)
    s = s.replace('width="1400" height="640" viewBox="0 0 1400 640"', 'width="1400" height="520" viewBox="0 120 1400 520"')
    return s + footer()

for name, fn in [("D1-00_hero", hero), ("D1-02_chain_vs_graph", chain_vs_graph), ("I1-03_workers_belts", conveyor)]:
    (OUT / f"{name}.svg").write_text(fn()); print("wrote", name)
