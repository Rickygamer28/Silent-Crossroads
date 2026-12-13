"""Draws the drill textures (our own art): the body and grip (rod layer, tinted by the rod material), the bit (main
layer, tinted by the head material), the untinted details (chuck, vents, battery pack, charge light, shine), and the
drill head blueprint (the bit alone, with its flutes), which the Drill Head Cast is also cut from.

Run: python3 tools/art/drill_art.py   (PREVIEW=1 also writes /tmp/drill_preview.png)
"""
import os
from PIL import Image
G = """
...............b
.............bbb
............bbbb
...........bbbbb
..........bbbbb.
.........bbbbbb.
........bbbbbb..
.......cccccc...
......hcccchh...
....hhhhhhhhh...
...hhhhhhhhh....
..hhhhhhhhh.....
..hhhhhhggg.....
...hhh..gggg....
.......ppppp....
.......ppppp....
"""
rows=G.strip("\n").split("\n")
assert len(rows)==16 and all(len(r)==16 for r in rows), [len(r) for r in rows]
W=16
reg={(x,y):c for y,r in enumerate(rows) for x,c in enumerate(r) if c!='.'}
def isedge(x,y,group):
    return any(reg.get(p) not in group for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)))
rod=Image.new('RGBA',(W,W)); main=Image.new('RGBA',(W,W)); hi=Image.new('RGBA',(W,W))
def put(im,x,y,v,a=255):
    if isinstance(v,tuple): im.putpixel((x,y),v)
    else: im.putpixel((x,y),(v,v,v,a))
BODY={'h','g','c','p'}
for (x,y),c in reg.items():
    if c=='b':
        if isedge(x,y,{'b'}) and not any(reg.get(p)=='c' for p in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))):
            put(main,x,y,72)
        else:
            band=(x-y)%3
            v=[240,195,120][band]
            if (x+y)>=17: v=int(v*0.82)       # lower side in shade
            put(main,x,y,v)
            if band==0 and (x+y)<=15: put(hi,x,y,(255,255,255,140))
    elif c=='c':
        dark=isedge(x,y,BODY|{'b'})
        put(hi,x,y,(40,40,46,255) if dark else ((150,152,160,255) if (x+y)<=14 else (95,97,105,255)))
    elif c=='p':   # battery pack: dark casing, untinted
        put(hi,x,y,(28,28,32,255) if isedge(x,y,BODY) else (62,64,70,255))
    else:
        if isedge(x,y,BODY): put(rod,x,y,48)
        else:
            s=x+y
            if c=='h': v=235 if s<=12 else 212 if s<=14 else 186 if s<=16 else 158
            else: v=180 if x<=9 and s<=21 else 140
            put(rod,x,y,v)
# details on the housing (untinted): vent slots and a trigger
for (x,y) in [(5,11),(6,10),(6,12),(7,11)]:
    if reg.get((x,y))=='h' and not isedge(x,y,BODY): hi.putpixel((x,y),(30,30,34,170))
for (x,y) in [(8,13)]:
    if reg.get((x,y)): hi.putpixel((x,y),(35,35,38,230))
hi.putpixel((10,14),(90,235,110,255))   # the battery's charge light
hi.putpixel((9,14),(70,170,85,255))
# the housing's back cap, a shade darker
for (x,y) in [(3,11),(3,12),(4,12),(4,13),(3,10)]:
    if reg.get((x,y))=='h' and not isedge(x,y,BODY): rod.putpixel((x,y),(150,150,150,255))
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "main", "resources", "assets",
                   "silentcrossroads", "textures", "item")
os.makedirs(os.path.join(OUT, "drill"), exist_ok=True)
for n, im in (("drill/rod", rod), ("drill/main", main), ("drill/_highlight", hi)):
    im.save(os.path.join(OUT, n + ".png"))
# blueprint: a drill bit drawn large (a cone from the shank at the lower left to the tip at the upper right), its
# outline and the edges of its spiral flutes, like Silent Gear's blueprints show a part's lines
import math
bp = Image.new("RGBA", (W, W))
x0, y0, x1, y1 = 2.0, 14.0, 14.6, 1.4
L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
cone = {}
for y in range(W):
    for x in range(W):
        px, py = x + 0.5 - x0, y + 0.5 - y0
        t, s_ = px * ux + py * uy, px * nx + py * ny
        if 0 <= t <= L and abs(s_) <= 3.4 * (1 - t / L) + 0.3:
            cone[(x, y)] = (t, s_)
        elif -2.6 <= t < 0 and abs(s_) <= 1.1:     # the shank the chuck grips
            cone[(x, y)] = (t, s_)
for (x, y), (t, s_) in cone.items():
    edge = any(q not in cone for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
    flute = t > 0.6 and int(math.floor(t - s_ * 0.9)) % 3 == 0
    if edge or flute:
        bp.putpixel((x, y), (255, 255, 255, 255))
bp.save(os.path.join(OUT, "blueprint_drill.png"))
if os.environ.get("PREVIEW") is None:
    raise SystemExit
def tint(im,c):
    o=Image.new('RGBA',(W,W))
    for y in range(W):
        for x in range(W):
            r_,g_,b_,a_=im.getpixel((x,y))
            if a_: o.putpixel((x,y),(r_*c[0]//255,g_*c[1]//255,b_*c[2]//255,a_))
    return o
P=Image.new('RGBA',(5*W*10,W*10),(139,139,139,255))
for i,(rc,mc) in enumerate([((150,110,70),(215,215,225)),((120,120,130),(80,220,220)),((90,60,40),(255,190,60)),((60,60,70),(170,60,230)),((200,200,205),(230,60,60))]):
    c=Image.new('RGBA',(W,W)); c.alpha_composite(tint(rod,rc)); c.alpha_composite(tint(main,mc)); c.alpha_composite(hi)
    P.alpha_composite(c.resize((W*9,W*9),Image.NEAREST),(i*W*10+5,5))
P.save('/tmp/drill_preview.png')
