"""The drill's 3D model and textures (our own art), and the drill head and blueprint icons.

The drill is a cordless power drill built of cubes, pointing along +X: a motor housing, back cap with vents, chuck,
a long bit of rings in two shades (like spiral flutes), a pistol grip with a trigger, and a battery pack with a red
stripe and a green charge light. Faces with tintindex 0 (housing, grip) take the rod material's colour and tintindex 1
(the bit) the head material's, through Silent Gear's own item colours, so the textures here are greyscale; the chuck,
trigger and battery keep their own colours.

Run: python3 tools/art/drill_art.py   (PREVIEW=1 also renders /tmp/drill_preview.png with tools/art/model_preview.py)
"""
import json
import math
import os
import random
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "..", "src", "main", "resources", "assets", "silentcrossroads")
TEX = os.path.join(RES, "textures", "item")
NS = "silentcrossroads"
W=16
def img(fn):
    im=Image.new('RGBA',(W,W))
    for y in range(W):
        for x in range(W):
            c=fn(x,y)
            if c is not None: im.putpixel((x,y),c if len(c)==4 else c+(255,))
    return im
rnd=random.Random(3)
# body: light plastic with a darker lower band and a subtle edge frame (tinted by the rod material)
def body(x,y):
    v=225 if y<5 else 200 if y<11 else 170
    if x in (0,15) or y in (0,15): v-=40
    v+=rnd.choice((0,0,-4,4))
    return (v,v,v)
# grip: rubbery ribs
def grip(x,y):
    v=185 if (y%3)!=0 else 150
    if x in (0,15): v-=30
    return (v,v,v)
# bit: spiral flutes, diagonal stripes (tinted by the head material)
def bit(x,y):
    v=245 if (x+y)%3 else 215
    return (v,v,v)
# metal (untinted): steel with grooves
def metal(x,y):
    v=170 if (x%4) else 110
    if y in (0,15): v-=30
    return (v,v+2,v+8)
def dark(x,y):
    v=60 if (x%3) else 45
    return (v,v,v+4)
# vents on the back cap
def cap(x,y):
    if 3<=x<=12 and y%3==1: return (28,28,32)
    return (70,72,78)
def battery(x,y):
    if y in (6,7): return (175,40,40)   # a red stripe
    return (55,57,63) if (x+y)%7 else (65,67,73)
def led(x,y): return (90,240,110)
def bitdark(x,y):
    v=135 if (x+y)%3 else 115
    return (v,v,v)
def bitlight(x,y): return None
tex={n:img(f) for n,f in dict(body=body,grip=grip,bit=bit,bitdark=bitdark,metal=metal,dark=dark,cap=cap,battery=battery,led=led).items()}

def box(f,t,texname,tint=None,rot=None,faces=None):
    el={'from':f,'to':t,'faces':{}}
    for side in (faces or ['north','south','east','west','up','down']):
        fc={'texture':'#'+texname}
        if tint is not None: fc['tintindex']=tint
        el['faces'][side]=fc
    if rot: el['rotation']=rot
    return el
GR={'angle':-22.5,'axis':'z','origin':[5,8,8]}
els=[
 box([1.5,8,5.5],[8,13,10.5],'body',0),                # motor housing
 box([2,13,6],[7.5,13.5,10],'body',0),                 # rounded top
 box([2,7.5,6],[7.5,8,10],'body',0),                   # rounded bottom
 box([2,8.5,5],[7.5,12.5,5.5],'body',0),               # rounded sides
 box([2,8.5,10.5],[7.5,12.5,11],'body',0),
 box([0.75,8.5,6],[1.5,12.5,10],'cap'),                # back cap with vents
 box([8,8.5,6.25],[9,12.5,9.75],'dark'),               # nose collar
 box([9,8.75,6.25],[10.75,12.25,9.75],"metal"),          # chuck
]
# the bit: a long cone of rings, light and dark in turn like spiral flutes (tinted by the head material)
x=10.75; r=1.9; k=0
while x<16:
    w=0.85
    els.append(box([x,10.5-r,8-r],[min(16,x+w),10.5+r,8+r],'bit' if k%2==0 else 'bitdark',1))
    x+=w; r=max(0.3,r-0.27); k+=1
els+=[
 box([3.5,2,6.25],[6.5,8,9.75],'grip',0,GR),           # grip
 box([6.5,5.5,7.25],[7.25,7,8.75],'dark',None,GR),     # trigger
 box([0,0,5.25],[6,2.4,10.75],'battery'),               # battery pack
 box([6,0.8,7.5],[6.25,1.6,8.5],'led'),                # charge light
]

model = {
    "textures": {"particle": f"{NS}:item/drill/body", **{n: f"{NS}:item/drill/{n}" for n in tex}},
    "elements": els,
    "display": {
        # third person: pointing forward out of the fist, the grip in the hand
        "thirdperson_righthand": {"rotation": [0, -90, 95], "translation": [0, 0, -1.5], "scale": [0.85, 0.85, 0.85]},
        # first person: pointing ahead like a tool held ready
        "firstperson_righthand": {"rotation": [0, 95, 5], "translation": [1.13, 0.7, -2.5], "scale": [0.68, 0.68, 0.68]},
        "gui": {"rotation": [15, -20, 0], "translation": [0, 0.5, 0], "scale": [1.0, 1.0, 1.0]},
        "ground": {"rotation": [0, 0, 0], "translation": [0, 2, 0], "scale": [0.5, 0.5, 0.5]},
        "fixed": {"rotation": [0, 0, 0], "translation": [0, 0, 0], "scale": [0.9, 0.9, 0.9]},
        "head": {"rotation": [0, -90, 0], "translation": [0, 8, 0], "scale": [0.8, 0.8, 0.8]},
    },
}


def head_icon():
    """The drill head item and blueprint: a big bit, a cone from its shank (lower left) to its tip (upper right)."""
    W = 16
    x0, y0, x1, y1 = 2.0, 14.0, 14.6, 1.4
    L = math.hypot(x1 - x0, y1 - y0); ux, uy = (x1 - x0) / L, (y1 - y0) / L; nx, ny = -uy, ux
    cone = {}
    for y in range(W):
        for x in range(W):
            px, py = x + 0.5 - x0, y + 0.5 - y0
            t, s = px * ux + py * uy, px * nx + py * ny
            if 0 <= t <= L and abs(s) <= 3.4 * (1 - t / L) + 0.3:
                cone[(x, y)] = (t, s)
            elif -2.6 <= t < 0 and abs(s) <= 1.1:
                cone[(x, y)] = (t, s)
    head, bp = Image.new("RGBA", (W, W)), Image.new("RGBA", (W, W))
    for (x, y), (t, s) in cone.items():
        edge = any(q not in cone for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        flute = t > 0.6 and int(math.floor(t - s * 0.9)) % 3 == 0
        if t < 0:
            v = 70 if edge else 150                       # shank
        elif edge:
            v = 80
        else:
            v = 125 if flute else (245 if s < 0 else 205)
        head.putpixel((x, y), (v, v, v, 255))
        if edge or flute:
            bp.putpixel((x, y), (255, 255, 255, 255))
    return head, bp


def main():
    os.makedirs(os.path.join(TEX, "drill"), exist_ok=True)
    for old in os.listdir(os.path.join(TEX, "drill")):
        os.remove(os.path.join(TEX, "drill", old))
    for n, t in tex.items():
        t.save(os.path.join(TEX, "drill", n + ".png"))
    head, bp = head_icon()
    head.save(os.path.join(TEX, "drill", "head.png"))
    bp.save(os.path.join(TEX, "blueprint_drill.png"))
    with open(os.path.join(RES, "models", "item", "drill.json"), "w") as f:
        json.dump(model, f, indent=1)
        f.write("\n")
    if os.environ.get("PREVIEW"):
        sys.path.insert(0, HERE)
        import model_preview as R
        mats = [((150, 110, 70), (215, 215, 225)), ((120, 120, 130), (80, 220, 220)), ((90, 60, 40), (255, 190, 60)),
                ((60, 60, 70), (170, 60, 230)), ((200, 200, 205), (230, 60, 60))]
        texmap = {n: t for n, t in tex.items()}
        P = Image.new("RGBA", (len(mats) * 260, 260), (139, 139, 139, 255))
        for j, (rc, mc) in enumerate(mats):
            P.alpha_composite(R.render(model, texmap, {0: rc, 1: mc}, rot=(15, -20, 0)), (j * 260, 0))
        P.save("/tmp/drill_preview.png")


if __name__ == "__main__":
    main()
