"""The drill's 3D model and textures (our own art), and the drill head and blueprint icons.

The drill is a cordless power drill built of 41 cubes, pointing along +X: a rounded motor housing with side vent
grilles, a vented rear cap and a forward/reverse switch; a ribbed torque collar and a knurled chuck; a long twist bit
made of square segments turned in turn by 45 degrees, thinning to a point (it reaches past the block's edge); a pistol
grip with rubber pads, a trigger and a work light; and a battery pack with a red band, release button and a three-light
charge gauge. Faces with tintindex 0 (housing, grip) take the body's colour, tintindex 1 (the back two
thirds of the bit) the coating's or else the head's, and tintindex 3 (the front third) the tip upgrade's or else the head's, through Silent Gear's own item colours, so the textures here are greyscale; the chuck,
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
FRAMES = 4   # DrillClient.FRAMES
WIDE_SCALE = 1.45   # how much thicker the bit is with the Wide Plate upgrade
UPGRADE_ORDER = ["wide", "magnetic", "red_card", "road_maker", "binding"]   # DrillClient's item properties
W=16
rnd=random.Random(7)
def img(fn):
    im=Image.new('RGBA',(W,W))
    for y in range(W):
        for x in range(W):
            c=fn(x,y)
            if c is not None: im.putpixel((x,y),c if len(c)==4 else c+(255,))
    return im
def g(v): v=max(0,min(255,int(v))); return (v,v,v)
# ---- greyscale, tinted by the rod material
def body(x,y):           # moulded housing: soft top light, a seam line, a subtle grain
    v=232-y*3+rnd.choice((0,0,-3,3))
    if y==9: v-=28            # panel seam
    if x in (0,15): v-=18
    return g(v)
def body_dark(x,y):      # the housing's lower band
    return g(165-y*2+rnd.choice((0,-3,3)))
def grip(x,y):           # grip front and back, with finger ribs
    v=196 if y%4 else 160
    return g(v-(10 if x in (0,15) else 0))
# ---- greyscale, tinted by the head material
def bit(x,y):            # twist bit: bright land, darker flute
    v=[250,232,188,140][(x+y)%4]
    return g(v)
def bit_tip(x,y): return g(250 if (x+y)%3 else 205)
# ---- untinted
def rubber(x,y):          # light grey: tinted dark rubber, or a Grip part's colour (DrillClient tintindex 4)
    v=225 if (x+y)%4 else 190
    return (v,v,v)
def metal(x,y):          # chuck: knurled steel
    v=200 if (x+y)%2 else 150
    if y in (0,15): v-=40
    return (v-6,v-2,v+6)
def collar(x,y):         # torque collar: ribs with a white index mark
    if x%3==0: return (40,40,46)
    if y==2 and x%6==1: return (235,235,235)
    return (78,80,88)
def vents(x,y):
    if y%3==0 or x in (0,15): return (70,72,80)
    return (22,22,26)
def cap(x,y):
    r=math.hypot(x-7.5,y-7.5)
    if r<2.2: return (110,112,120)
    return (36,36,40) if int(r)%2 else (64,66,72)
def dark(x,y): return (46,46,52) if (x%3) else (56,56,62)
def battery(x,y):
    if 5<=y<=6: return (190,40,38)       # red band
    if y in (0,15): return (32,32,36)
    return (52,54,60) if (x+y)%6 else (60,62,68)
def red(x,y): return (210,50,45)
def led(x,y): return (110,245,120)
def led_off(x,y): return (40,90,48)
def led_white(x,y): return (250,248,220)
def clip(x,y): return (150,152,160) if y%5 else (110,112,120)
def mag_red(x,y): return (200,40,40) if (x+y)%5 else (170,30,30)
def mag_tip(x,y): return (210,212,220)
def card(x,y): return (250,250,250) if 6<=y<=8 else (215,35,35)
def hazard(x,y): return (240,200,30) if ((x+y)//3)%2 else (30,30,30)
def cord(x,y): v=235 if (x+y)%3 else 195; return (v,v,v)
tex={n:img(f) for n,f in dict(mag_red=mag_red,mag_tip=mag_tip,card=card,hazard=hazard,cord=cord,body=body,body_dark=body_dark,grip=grip,bit=bit,bit_tip=bit_tip,rubber=rubber,
     metal=metal,collar=collar,vents=vents,cap=cap,dark=dark,battery=battery,red=red,led=led,led_off=led_off,led_white=led_white).items()}
ALL=['north','south','east','west','up','down']
def box(f,t,texname,tint=None,rot=None,faces=ALL,tex_by_face=None):
    el={'from':[round(v,3) for v in f],'to':[round(v,3) for v in t],'faces':{}}
    for side in faces:
        fc={'texture':'#'+((tex_by_face or {}).get(side,texname))}
        if tint is not None: fc['tintindex']=tint
        el['faces'][side]=fc
    if rot: el['rotation']=rot
    return el
els=[]
A=els.append
# ---------------- motor housing (octagonal, tinted 0)
A(box([1.5,8.5,5.25],[7.5,12.5,10.75],'body',0,tex_by_face={'down':'body_dark'}))
A(box([1.75,12.5,6.0],[7.25,13.4,10.0],'body',0))            # top bevel
A(box([1.75,7.6,6.0],[7.25,8.5,10.0],'body_dark',0))          # bottom bevel
A(box([1.75,9.25,4.6],[7.25,11.75,5.25],'body',0))           # side bevels
A(box([1.75,9.25,10.75],[7.25,11.75,11.4],'body',0))
A(box([7.5,8.75,5.75],[8.5,12.25,10.25],'body',0))            # front taper
A(box([7.5,9.25,5.4],[8.4,11.75,5.75],'body',0)); A(box([7.5,9.25,10.25],[8.4,11.75,10.6],'body',0))
A(box([0.9,9.0,6.0],[1.5,12.0,10.0],'body_dark',0))           # rear dome
A(box([0.4,9.5,6.5],[0.9,11.5,9.5],'cap'))                    # rear cap with vents
A(box([2.25,9.6,4.5],[5.25,11.4,4.6],'vents'))                # side vent grilles
A(box([2.25,9.6,11.4],[5.25,11.4,11.5],'vents'))
A(box([6.0,7.3,4.9],[7.0,7.9,11.1],'dark'))                   # forward/reverse switch through the body
A(box([7.3,8.55,5.2],[7.55,12.45,10.8],'dark'))                # trim ring between housing and nose
# ---------------- front: torque collar, chuck (untinted)
A(box([8.5,8.6,6.1],[9.6,12.4,9.9],'collar'))
A(box([8.6,9.0,5.7],[9.5,12.0,10.3],'collar'))
A(box([9.6,9.0,6.5],[11.2,12.0,9.5],'metal'))
A(box([9.7,9.4,6.1],[11.1,11.6,9.9],'metal'))
A(box([11.2,9.5,7.0],[11.9,11.5,9.0],'metal'))                # chuck nose
# ---------------- the bit (tinted 1): twisted square segments, getting thinner, then a point
cy,cz=10.5,8.0
x=11.9; half=1.25; k=0
angles=[0,45]
# the bit's front third takes the tip upgrade's colour (tintindex 3), the rest the coating's (tintindex 1); without
# them both show the head material (DrillClient's item colours)
TIP_FROM = 11.9 + (18.1 - 11.9) * 2 / 3
while x<17.3:
    w=0.7
    A(box([x,cy-half,cz-half],[x+w,cy+half,cz+half],'bit',3 if x >= TIP_FROM else 1,{'angle':angles[k%len(angles)],'axis':'x','origin':[x,cy,cz]}))
    x+=w; half=max(0.45,half-0.11); k+=1
A(box([x,cy-0.4,cz-0.4],[x+0.45,cy+0.4,cz+0.4],'bit_tip',3,{'angle':45,'axis':'x','origin':[x,cy,cz]}))
A(box([x+0.45,cy-0.18,cz-0.18],[x+0.8,cy+0.18,cz+0.18],'bit_tip',3))
# ---------------- grip (tinted 0) with rubber pads, trigger
GR={'angle':-22.5,'axis':'z','origin':[4.5,8.0,8.0]}
A(box([3.0,1.4,6.3],[6.0,9.0,9.7],'grip',0,GR))   # tilted: runs from inside the battery cap up into the housing
A(box([3.3,3.0,6.0],[5.7,5.6,6.3],'rubber',None,GR)); A(box([3.3,3.0,9.7],[5.7,5.6,10.0],'rubber',None,GR))
A(box([2.7,3.2,6.8],[3.0,6.6,9.2],'rubber',None,GR))          # back strip
A(box([6.0,6.0,7.2],[6.8,7.4,8.8],'dark',None,GR))            # trigger
A(box([7.25,8.0,7.0],[8.4,8.75,9.0],'dark'))                     # work light housing, under the nose
A(box([8.4,8.1,7.4],[8.6,8.6,8.6],'led_white'))                # work light
# ---------------- battery pack (untinted) with release button, charge gauge, belt clip
A(box([-0.2,0.0,4.9],[6.6,2.1,11.1],'battery'))
A(box([0.3,2.1,5.4],[6.0,2.7,10.6],'body_dark',0))            # the foot of the housing on the battery
A(box([6.6,0.6,7.0],[7.0,1.5,9.0],'red'))                     # release button
for i,t in enumerate(('led','led','led_off')):                # charge gauge on the side
    A(box([0.6+i*0.8,0.8,11.1],[1.1+i*0.8,1.3,11.2],t))

_GR = {'angle': -22.5, 'axis': 'z', 'origin': [4.5, 8.0, 8.0]}
UPGRADE_PARTS = {
    "wide": [],
    "magnetic": [box([3, 14.4, 7.4], [6, 15, 8.6], 'mag_red'), box([3, 13.4, 7.4], [3.6, 14.4, 8.6], 'mag_red'),
                 box([5.4, 13.4, 7.4], [6, 14.4, 8.6], 'mag_red'), box([3, 13.2, 7.4], [3.6, 13.6, 8.6], 'mag_tip'),
                 box([5.4, 13.2, 7.4], [6, 13.6, 8.6], 'mag_tip')],
    "red_card": [box([2.4, 9.2, 11.4], [5.6, 12.8, 11.6], 'card')],
    "road_maker": [box([0.3, 0.3, 11.1], [6.3, 1.9, 11.25], 'hazard'), box([0.3, 0.3, 4.75], [6.3, 1.9, 4.9], 'hazard')],
    "binding": [box([2.9, 6.2, 6.2], [6.1, 6.6, 9.8], 'cord', 5, _GR), box([2.9, 5.4, 6.2], [6.1, 5.8, 9.8], 'cord', 5, _GR)],
}
model = {
    "textures": {"particle": f"{NS}:item/drill/body", **{n: f"{NS}:item/drill/{n}" for n in tex}},
    "elements": els,
    "display": {
        # third person: pointing forward out of the fist, the grip in the hand
        # checked with tools/art/hand_preview.py (vanilla's first/third person transforms): upright in the fist, bit
        # angled forward and down like a drill held at your side, the fist round the grip (angles solved from the
        # wanted bit direction; translation = -(rotation x scale x (grip - centre))); in first person the whole drill shows at the lower right, bit at the crosshair
        "thirdperson_righthand": {"rotation": [-144, 90, -170.6], "translation": [0, 3.85, -0.57], "scale": [0.85, 0.85, 0.85]},
        # first person: pointing ahead like a tool held ready
        "firstperson_righthand": {"rotation": [5, 105, 10], "translation": [-3.5, 1.5, -10], "scale": [0.62, 0.62, 0.62]},
        "gui": {"rotation": [15, -20, 0], "translation": [-0.75, 0.5, 0], "scale": [0.85, 0.85, 0.85]},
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
    head = Image.new("RGBA", (W, W))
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
    return head, blueprint_outline()


def blueprint_outline():
    """The drill head drawn the way Silent Gear draws its blueprints: a thin white outline on a 45 degree line,
    a hollow shank from the lower left corner and a cone to the upper right, with two spiral flutes across it."""
    x0, y0, rod, hw, tip = 1.0, 15.0, 4.3, 4.3, 14.5
    r2 = math.sqrt(2)
    Lc = (tip - x0) * r2
    shape = {}
    for y in range(16):
        for x in range(16):
            px, py = x + .5 - x0, y + .5 - y0
            t, s = (px - py) / r2, (px + py) / r2
            if 0 <= t < rod and abs(s) <= 1.0:
                shape[(x, y)] = (t, s)
            elif rod <= t <= Lc and abs(s) <= hw * (Lc - t) / (Lc - rod) + 0.2:
                shape[(x, y)] = (t, s)
    bp = Image.new("RGBA", (16, 16))
    for (x, y), (t, s) in shape.items():
        edge = any(q not in shape for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)))
        flute = t > rod + 1 and any(abs(t + 0.7 * s - c) < 0.36 for c in (8.0, 11.5))
        if edge or flute:
            bp.putpixel((x, y), (255, 255, 255, 255))
    return bp


BODY_ICON = [
    "................",
    "................",
    "..OOOOOOOO......",
    ".O11111111O.....",
    ".O12222222OO....",
    ".O2v2v2v22OO....",
    ".O22222222O.....",
    ".O33333333O.....",
    "..OO3333OO......",
    "....O333O.......",
    "....O333O.......",
    "....O3t3O.......",
    "...O33333O......",
    "...OOOOOOO......",
    "................",
    "................",
]


def body_icons():
    """The Drill Body item (greyscale, tinted by its material) and its blueprint outline."""
    tones = {"O": 50, "1": 238, "2": 205, "3": 165, "v": 70, "t": 60}
    icon, bp = Image.new("RGBA", (16, 16)), Image.new("RGBA", (16, 16))
    for y, row in enumerate(BODY_ICON):
        for x, c in enumerate(row):
            if c in tones:
                v = tones[c]
                icon.putpixel((x, y), (v, v, v, 255))
                if c == "O" or c in "vt":
                    bp.putpixel((x, y), (255, 255, 255, 255))
    return icon, bp


def module_icon(symbol, color):
    """A drill module: a dark circuit board with gold pins and a coloured symbol."""
    im = Image.new("RGBA", (16, 16))
    for y in range(3, 13):
        for x in range(2, 14):
            edge = x in (2, 13) or y in (3, 12)
            v = (30, 32, 36) if edge else ((52, 58, 56) if (x + y) % 5 else (60, 68, 64))
            im.putpixel((x, y), v + (255,))
    for x in range(4, 13, 2):                      # gold pins
        im.putpixel((x, 13), (220, 180, 60, 255))
        im.putpixel((x, 2), (220, 180, 60, 255))
    for (x, y) in symbol:
        im.putpixel((x, y), color + (255,))
    return im


MODULE_ICONS = {
    "speed": ([(5, 5), (6, 6), (7, 7), (6, 8), (5, 9), (8, 5), (9, 6), (10, 7), (9, 8), (8, 9)], (250, 220, 60)),
    "efficiency": ([(9, 5), (10, 5), (7, 6), (8, 6), (9, 6), (10, 6), (6, 7), (7, 7), (8, 7), (10, 7), (6, 8), (7, 8),
                    (9, 8), (6, 9), (8, 9), (5, 10)], (90, 230, 110)),   # a leaf
    "area": ([(x, y) for x in (5, 7, 9) for y in (5, 7, 9)] + [(x, y) for x in (6, 8, 10) for y in (6, 8, 10)][:0],
             (80, 170, 250)),
    "capacity": ([(x, y) for x in range(5, 11) for y in (5, 10)] + [(5, y) for y in range(5, 11)]
                 + [(10, y) for y in range(5, 11)] + [(11, 7), (11, 8)] + [(x, y) for x in range(6, 9) for y in range(6, 10)],
                 (235, 70, 60)),
    # a feather
    "silk_touch": ([(10, 5), (9, 6), (10, 6), (8, 7), (9, 7), (7, 8), (8, 8), (6, 9), (7, 9), (5, 10)], (240, 240, 250)),
    # a gem
    "fortune": ([(7, 5), (8, 5), (6, 6), (9, 6), (5, 7), (10, 7), (6, 8), (9, 8), (7, 9), (8, 9), (7, 7), (8, 7)], (80, 225, 245)),
    # a flame
    "auto_smelt": ([(8, 4), (7, 5), (8, 5), (7, 6), (8, 6), (9, 6), (6, 7), (7, 7), (9, 7), (6, 8), (8, 8), (9, 8),
                    (6, 9), (7, 9), (8, 9), (9, 9), (7, 10), (8, 10)], (250, 140, 40)),
    # a ring (a hole)
    "void": ([(7, 5), (8, 5), (6, 6), (9, 6), (5, 7), (10, 7), (5, 8), (10, 8), (6, 9), (9, 9), (7, 10), (8, 10)], (170, 90, 240)),
    # a torch
    "torch": ([(8, 5), (7, 6), (8, 6), (8, 7), (8, 8), (8, 9), (8, 10)], (250, 210, 80)),
}


def main():
    os.makedirs(os.path.join(TEX, "drill"), exist_ok=True)
    for old in os.listdir(os.path.join(TEX, "drill")):
        os.remove(os.path.join(TEX, "drill", old))
    for n, t in tex.items():
        t.save(os.path.join(TEX, "drill", n + ".png"))
    head, bp = head_icon()
    head.save(os.path.join(TEX, "drill", "head.png"))
    bp.save(os.path.join(TEX, "blueprint_drill.png"))
    icon, body_bp = body_icons()
    icon.save(os.path.join(TEX, "drill", "body_icon.png"))
    body_bp.save(os.path.join(TEX, "blueprint_drill_body.png"))
    for name, (symbol, color) in MODULE_ICONS.items():
        module_icon(symbol, color).save(os.path.join(TEX, "drill", f"module_{name}.png"))
    # the spinning bit: drill_base holds the textures and display, drill.json the still model plus an override per
    # frame of the silentcrossroads:spin property (DrillClient.java), each frame turning the bit 22.5 degrees further
    models = os.path.join(RES, "models", "item")
    def save(name, obj):
        with open(os.path.join(models, name + ".json"), "w") as f:
            json.dump(obj, f, separators=(",", ":"))   # compact: there are 128 of these
            f.write("\n")
    save("drill_base", {"textures": model["textures"], "display": model["display"]})
    # every look the drill can have: the spinning bit (silentcrossroads:spin, four frames) times the upgrades that show
    # (each an item property, DrillClient.java): a magnet on top, a red card in the side, hazard stripes on the battery,
    # a cord wrapped round the grip (tinted by the binding), and a 45% thicker bit for the Wide Plate. The grip's rubber
    # pads are tinted by a Grip part (tintindex 4), so that needs no extra models.
    def frame_elements(frame, flags):
        out = json.loads(json.dumps(els))
        for el in out:
            tex_name = next(iter(el["faces"].values()))["texture"]
            r = el.get("rotation")
            if r and r["axis"] == "x":
                r["angle"] = ((r["angle"] + 22.5 * frame + 45) % 90) - 45
            if "wide" in flags and tex_name in ("#bit", "#bit_tip"):
                for axis, centre in ((1, cy), (2, cz)):
                    for key in ("from", "to"):
                        el[key][axis] = round(centre + (el[key][axis] - centre) * WIDE_SCALE, 3)
            if tex_name == "#rubber":
                for f in el["faces"].values():
                    f["tintindex"] = 4
        for flag in UPGRADE_ORDER:
            if flag in flags:
                out += json.loads(json.dumps(UPGRADE_PARTS[flag]))
        return out
    combos = sorted((tuple(f for i, f in enumerate(UPGRADE_ORDER) if mask >> i & 1) for mask in range(1 << len(UPGRADE_ORDER))),
                    key=lambda c: (len(c), [UPGRADE_ORDER.index(f) for f in c]))
    overrides, keep = [], set()
    for flags in combos:            # the last matching override wins: plainer looks first, then frames in order
        for frame in range(FRAMES):
            name = "drill" + "".join("_" + f for f in flags) + (f"_spin_{frame}" if frame else "")
            if name == "drill":
                continue
            pred = {f"{NS}:{f}": 1 for f in flags}
            if frame:
                pred[f"{NS}:spin"] = frame / FRAMES
            overrides.append({"predicate": pred, "model": f"{NS}:item/{name}"})
            save(name, {"parent": f"{NS}:item/drill_base", "elements": frame_elements(frame, flags)})
            keep.add(name)
    save("drill", {"parent": f"{NS}:item/drill_base", "elements": frame_elements(0, ()), "overrides": overrides})
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from model_check import pieces    # every part must touch the rest: no floating bits in any look
    checks = [()] + [(f,) for f in UPGRADE_ORDER] + [tuple(UPGRADE_ORDER)]   # each upgrade must touch the drill itself
    for flags in checks:
        for frame in range(FRAMES):
            loose = pieces(frame_elements(frame, flags), gap=0.02)
            if len(loose) > 1:
                raise SystemExit(f"drill look {flags} frame {frame} comes apart: {loose}")
    for old in os.listdir(models):     # looks from older layouts
        n = old[:-5]
        if (n.startswith("drill_spin_") or n.startswith("drill_wide")) and n not in keep:
            os.remove(os.path.join(models, old))
    if os.environ.get("PREVIEW"):
        sys.path.insert(0, HERE)
        import model_preview as R
        mats = [((150, 110, 70), (215, 215, 225)), ((120, 120, 130), (80, 220, 220)), ((90, 60, 40), (255, 190, 60)),
                ((60, 60, 70), (170, 60, 230)), ((200, 200, 205), (230, 60, 60))]
        texmap = {n: t for n, t in tex.items()}
        P = Image.new("RGBA", (len(mats) * 260, 260), (139, 139, 139, 255))
        for j, (rc, mc) in enumerate(mats):
            P.alpha_composite(R.render(model, texmap, {0: rc, 1: mc}, rot=(15, -20, 0), scale=0.95), (j * 260, 0))
        P.save("/tmp/drill_preview.png")


if __name__ == "__main__":
    main()
