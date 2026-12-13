"""Draws the drill textures (our own art): the body and grip (rod layer, tinted by the rod material), the bit (main
layer, tinted by the head material), the highlight and the blueprint outline.

Run: python3 tools/art/drill_art.py  (writes into src/main/resources/assets/silentcrossroads/textures/item)
"""
from PIL import Image
import math
W=16
def blank(): return [[0]*W for _ in range(W)]
def seg_mask(x0,y0,x1,y1,hw0,hw1):
    m=blank(); L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; nx,ny=-uy,ux
    T=[[None]*W for _ in range(W)]
    for y in range(W):
        for x in range(W):
            px,py=x+0.5-x0,y+0.5-y0; t=px*ux+py*uy; s=px*nx+py*ny
            if -0.5<=t<=L+0.5:
                hw=hw0+(hw1-hw0)*max(0,min(1,t/L))
                if abs(s)<=hw: m[y][x]=1; T[y][x]=(t,s,hw)
    return m,T
# bit: base at (6.5,9.5) -> tip (15.3,0.7)
bit,BT=seg_mask(6.0,8.6,15.4,0.6,2.7,0.25)
# body: housing behind the bit, along the same axis
body,_=seg_mask(1.2,13.0,6.4,7.8,1.9,2.3)
# grip: hangs from the housing toward the bottom right
grip,_=seg_mask(3.6,10.6,7.4,15.2,1.2,1.3)
for y in range(W):
    for x in range(W):
        if bit[y][x]: body[y][x]=0; grip[y][x]=0
        if body[y][x]: grip[y][x]=0
def outline(m):
    return [[1 if m[y][x] and any(not(0<=xx<W and 0<=yy<W) or not m[yy][xx] for xx,yy in ((x+1,y),(x-1,y),(x,y+1),(x,y-1))) else 0 for x in range(W)] for y in range(W)]
rod=Image.new('RGBA',(W,W)); main=Image.new('RGBA',(W,W)); hi=Image.new('RGBA',(W,W))
def put(im,x,y,v,a=255): im.putpixel((x,y),(v,v,v,a))
both=[[body[y][x] or grip[y][x] for x in range(W)] for y in range(W)]
ob=outline(both); obit=outline(bit)
for y in range(W):
    for x in range(W):
        if both[y][x]:
            v = 70 if ob[y][x] else (205 if (x+y)<15 else 175)
            if grip[y][x] and not ob[y][x]: v=150
            put(rod,x,y,v)
        if bit[y][x]:
            t,s,hw=BT[y][x]
            band=int(math.floor(t*0.95 - s*0.8))%2
            v = 235 if band==0 else 160
            if obit[y][x]: v=85
            put(main,x,y,v)
            if band==0 and s>0.3 and not obit[y][x]: put(hi,x,y,255,110)
# chuck: a dark collar where the bit meets the body
for (x,y) in [(5,9),(6,10),(5,10),(6,9)]:
    if rod.getpixel((x,y))[3]: put(rod,x,y,95)
bp=Image.new('RGBA',(W,W))
full=[[1 if (both[y][x] or bit[y][x]) else 0 for x in range(W)] for y in range(W)]
of=outline(full)
for y in range(W):
    for x in range(W):
        if of[y][x]: bp.putpixel((x,y),(255,255,255,255))
# a line where the bit starts
for y in range(W):
    for x in range(W):
        if bit[y][x] and both[y][x-1 if x>0 else x] if False else False: pass
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "main", "resources", "assets", "silentcrossroads", "textures", "item")
os.makedirs(os.path.join(OUT, "drill"), exist_ok=True)
for n, im in (("drill/rod", rod), ("drill/main", main), ("drill/_highlight", hi), ("blueprint_drill", bp)):
    im.save(os.path.join(OUT, n + ".png"))
if os.environ.get("PREVIEW") is None:
    raise SystemExit
def tint(im,c):
    o=Image.new('RGBA',(W,W))
    for y in range(W):
        for x in range(W):
            r,g,b,a=im.getpixel((x,y))
            if a: o.putpixel((x,y),(r*c[0]//255,g*c[1]//255,b*c[2]//255,a))
    return o
P=Image.new('RGBA',(6*W*10,W*10),(139,139,139,255))
for i,(rc,mc) in enumerate([((150,110,70),(200,200,210)),((120,120,130),(80,220,220)),((90,60,40),(255,190,60)),((60,60,70),(170,60,230))]):
    c=Image.new('RGBA',(W,W)); c.alpha_composite(tint(rod,rc)); c.alpha_composite(tint(main,mc)); c.alpha_composite(hi)
    P.alpha_composite(c.resize((W*9,W*9),Image.NEAREST),(i*W*10+5,5))
head=Image.new('RGBA',(W,W)); head.alpha_composite(tint(main,(200,200,210))); head.alpha_composite(hi)
P.alpha_composite(head.resize((W*9,W*9),Image.NEAREST),(4*W*10+5,5))
bb=Image.new('RGBA',(W,W),(40,80,160,255)); bb.alpha_composite(bp); P.alpha_composite(bb.resize((W*9,W*9),Image.NEAREST),(5*W*10+5,5))
P.save('/tmp/drill_preview.png')
