import json,pathlib,sys
from PIL import Image, ImageDraw
R=pathlib.Path(__file__).resolve().parents[2]; P=R/"assets/photos"; m=json.loads((P/"manifest.json").read_text())
ks=sorted(m); a=int(sys.argv[1]) if len(sys.argv)>1 else 0; ks=ks[a:a+30]
W,H=320,200; im=Image.new("RGB",(W*5,(H+18)*6),"white"); d=ImageDraw.Draw(im)
for i,k in enumerate(ks):
    t=Image.open(P/f"{k}.jpg").convert("RGB"); t.thumbnail((W,H)); x,y=(i%5)*W,(i//5)*(H+18); im.paste(t,(x,y+18)); d.text((x+2,y+2),f"{k}: {m[k]['title'][5:50]}",fill="black")
im.save(R/"build/qa/photos.png")
