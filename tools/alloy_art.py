"""Item textures for the Silent Crossroads alloy ingots: iridescent fusions of their parent metals.

An alloy ingot is painted whole in the ingot shape (REGIONS). Its color flows smoothly along the bar through each
of its parent metals in turn, with no seams, mixed like paint (in OKLab) so the hues stay vivid where they meet.
Every pixel is shaded with the parents' own color ramps (alloy_palettes.py, sampled from their item textures:
only the colors), so the alloy keeps the hue shifts of the metals it came from: darkest on the outline, darker
down the side, a bright ridge along the front edge of the top face. Where a parent's own texture has a signature
detail, the alloy shows it where it sits on that metal's own ingot: Fiery metal's and Red Matter's glowing outline, ignitium's
flame stripes, an ice dragonsteel crystal, lightning dragonsteel's horns, enderite's veins, starmetal's stars. The painting is layer 1 of the item model and
covers the whole ingot; layer 0 is the vanilla iron ingot, tinted, which only shows if a resource pack removes it.

Run on its own to write the textures:  python3 tools/alloy_art.py
With a path, it also renders a preview sheet:  python3 tools/alloy_art.py preview.png
"""
import math
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from alloy_palettes import DETAIL_COLORS, PARENTS  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")

# Where the vanilla ingot's parts are, so the details land on the bar: o outline, t top face, s side.
REGIONS = [
    "................",
    "................",
    "..........oo....",
    ".......ooosss...",
    "....ooosttttss..",
    ".ooosttttttttss.",
    "otttttttttttttts",
    "ostttttttttttsso",
    "osstttttttssssso",
    "ossstttsssssssso",
    "ossstssssssssoo.",
    ".osstsssssooo...",
    "..ossssooo......",
    "...oooo.........",
    "................",
    "................",
]


def region(x, y):
    return REGIONS[y][x] if 0 <= x < 16 and 0 <= y < 16 else "."


def hexrgb(h):
    h = h.lstrip("#")[-6:]
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def blend(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


WHITE, NIGHT = (255, 255, 255), (8, 6, 18)
CELLS = [(x, y) for y in range(16) for x in range(16) if region(x, y) != "."]


def column(x):
    return [y for y in range(16) if region(x, y) != "."]


def top(x):
    """The top-face pixels of column x, from the back edge to the front edge."""
    return [y for y in column(x) if region(x, y) == "t"]


def side(x):
    """The side-face pixels of column x, below the top face."""
    t = top(x)
    return [y for y in column(x) if region(x, y) == "s" and (not t or y > t[-1])]



# ---- mixing colors like paint, in OKLab, keeping them as vivid as their parents ----

def _lin(c):
    c = c / 255
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _srgb(c):
    c = max(0.0, min(1.0, c))
    return round(255 * (12.92 * c if c <= 0.0031308 else 1.055 * c ** (1 / 2.4) - 0.055))


def to_lab(rgb):
    r, g, b = (_lin(v) for v in rgb)
    l_ = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m_ = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s_ = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def from_lab(lab):
    L, a, b = lab
    l_ = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (_srgb(4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_),
            _srgb(-1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_),
            _srgb(-0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_))


def mix(colors, weights):
    """A weighted mix that keeps the chroma: averaging opposite hues would go gray, so the result gets the parents'
    average saturation back."""
    labs = [to_lab(c) for c in colors]
    tot = sum(weights)
    L = sum(w * l[0] for w, l in zip(weights, labs)) / tot
    a = sum(w * l[1] for w, l in zip(weights, labs)) / tot
    b = sum(w * l[2] for w, l in zip(weights, labs)) / tot
    chroma = sum(w * math.hypot(l[1], l[2]) for w, l in zip(weights, labs)) / tot
    have = math.hypot(a, b)
    if have > 1e-6:
        k = min(chroma / have, 1.6)
        a, b = a * k, b * k
    return from_lab((L, a, b))


# ---- the parents' ramps ----

def ramp(parent):
    """Six shades, dark to light, spread out enough to shade an ingot even when the metal itself is flat."""
    shades = [hexrgb(c) for c in PARENTS[parent][0]]
    out = [shades[0]]
    for c in shades[1:]:
        prev = out[-1]
        if lum(c) < lum(prev) + 14:                  # too close to the shade below: lift it
            c = blend(c, WHITE, min(0.5, (lum(prev) + 14 - lum(c)) / 255 + 0.06))
        out.append(c)
    if lum(out[0]) > 70:                             # an outline needs to be dark
        out[0] = blend(out[0], NIGHT, 0.55)
    return out


def accent(parent):
    return hexrgb(PARENTS[parent][1])


# ---- along the bar ----

_T = {}


def along(x, y):
    """0 at the bar's left end, 1 at its right end (the bar runs up and to the right)."""
    if not _T:
        raw = {(cx, cy): cx - 0.4 * cy for cx, cy in CELLS}
        lo, hi = min(raw.values()), max(raw.values())
        _T.update({k: (v - lo) / (hi - lo) for k, v in raw.items()})
    return _T[(x, y)]


def shade_index(x, y):
    """Which shade of the ramp a pixel takes, from its place on the ingot (0 darkest .. 5 lightest): a bright ridge
    along the front edge of the top face, the top face a little darker toward the back, the side darker the lower it
    goes, the outline darkest."""
    r = region(x, y)
    if r == "o":
        return 0.35 if y < 8 else 0.0
    if r == "t":
        t = top(x)
        if y == t[-1]:
            return 4.7
        return 3.0 if y == t[0] else 3.5
    sd = side(x)
    k = sd.index(y) if y in sd else 0
    return (2.4, 1.7, 1.2, 0.9)[min(k, 3)]


def shade(rmp, i):
    lo = min(int(i), 5)
    hi = min(lo + 1, 5)
    return blend(rmp[lo], rmp[hi], i - lo)


# ---- the ingot ----

def paint(alloy):
    """The color at each point of the bar flows from one parent to the next (smoothstep between neighbors)."""
    ramps = [ramp(p) for p in alloy.parents]
    n = len(ramps)
    o = {}
    for x, y in CELLS:
        i = shade_index(x, y)
        if n == 1:
            o[(x, y)] = shade(ramps[0], i)
            continue
        t = along(x, y) * (n - 1)
        k = min(int(t), n - 2)
        f = t - k
        f = f * f * (3 - 2 * f)
        o[(x, y)] = mix([shade(ramps[k], i), shade(ramps[k + 1], i)], [1 - f, f])
    details(o, alloy)
    return o


# ---- each parent's signature detail, drawn where it sits on that metal's own ingot ----
# Drawn by hand for this ingot shape (no pixels taken from the other mods): Fiery metal's glow runs round the whole
# outline, the ice dragonsteel crystal grows over the right end, enderite's crack runs the length of the bar, ...

TOP_EDGE = {x: min(column(x)) for x in range(16) if column(x)}
UNDER = {(x, y) for x, y in CELLS if region(x, y) == "o" and y >= 9} | {(15, 7), (15, 8), (15, 9)}


def _put(o, c, color):
    if 0 <= c[0] < 16 and 0 <= c[1] < 16:
        o[c] = color


def stamp(o, grid, colors):
    """Paints a hand-drawn 16x16 grid: each letter is one of the detail's own colors, '.' leaves the pixel."""
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            if ch != ".":
                o[(x, y)] = hexrgb(colors[ch])


# Fiery metal's glowing outline: orange all round, pale yellow and white where it burns hottest.
RIM = [
    "................",
    "................",
    "..........WY....",
    ".......YYY......",
    "....OOO.........",
    ".YYO............",
    "W...............",
    "Y..............O",
    "O..............O",
    "O..............Q",
    "O............QQ.",
    ".O........QQQ...",
    "..O....QQQ......",
    "...QYWQ.........",
    "................",
    "................",
]

# An ice dragonsteel crystal cluster grown over the bar's right end: three shards, glowing mint at the roots.
ICE = [
    "...........W....",
    "..........DLN...",
    ".........LDCBW..",
    "........DCBCNLD.",
    ".........NLCBCND",
    "..........BLCMBD",
    "...........CLMCD",
    "............BMND",
    "............NBD.",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]

# Lightning dragonsteel's two bent horns, with its pink running down the bar under each.
HORNS = [
    "............W...",
    "...W........P...",
    "...P.......P....",
    "....P.......P...",
    ".....P......P...",
    ".....P......P...",
    ".....P......P...",
    ".....P.....P....",
    ".....P..........",
    ".....P..........",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]

# Enderite's crack: a bright forking line across the bar with darker purple at its edges.
VEINS = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "............E...",
    "..........FF.U..",
    "...EF...EF.K....",
    "..F.KFEF..UV....",
    "....U.VK...V....",
    "......U.....U...",
    "......K.........",
    "................",
    "................",
    "................",
    "................",
]

# Malignant pewter's violet glow along the underside and the right end.
GLOW = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...............V",
    "...............V",
    "..............RV",
    "...........RRRRV",
    ".V.....RRRRRRVV.",
    "..V..RRRRVVV....",
    "...VRVVV........",
    "....VV..........",
    "................",
    "................",
]

# Ignitium's flame bands along the top face.
FLAMES = [
    "................",
    "................",
    "................",
    "................",
    ".........BBA....",
    "......BBA....A..",
    "..AABH......HB..",
    "......AABBBA....",
    "..BBA...........",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]

STARS = [
    "................",
    "................",
    "................",
    "................",
    "................",
    "..........S.....",
    "......T.........",
    "...S.......T....",
    ".........S......",
    "................",
    ".....S..........",
    "................",
    "................",
    "................",
    "................",
    "................",
]


def rim(o, parent):
    stamp(o, RIM, DETAIL_COLORS[parent])


def underglow(o, parent):
    stamp(o, GLOW, DETAIL_COLORS[parent])


def flame_bands(o, parent):
    stamp(o, FLAMES, DETAIL_COLORS[parent])


def ice_crystal(o, parent):
    stamp(o, ICE, DETAIL_COLORS[parent])


def horns(o, parent):
    colors = DETAIL_COLORS[parent]
    for y, row in enumerate(HORNS):
        for x, ch in enumerate(row):
            if ch == ".":
                continue
            if region(x, y) == ".":
                o[(x, y)] = hexrgb(colors[ch])
            else:                                         # on the bar, the pink is a streak in the metal
                o[(x, y)] = blend(o[(x, y)], hexrgb(colors[ch]), 0.65)


def veins(o, parent):
    """The crack glows inside dark metal: the pixels around it darken first, then the crack is drawn."""
    dark = hexrgb(PARENTS[parent][0][0])
    lines = {(x, y) for y, row in enumerate(VEINS) for x, ch in enumerate(row) if ch != "."}
    for x, y in lines:
        for c in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if c in o and c not in lines and region(*c) != "o":
                o[c] = blend(o[c], dark, 0.55)
    stamp(o, VEINS, DETAIL_COLORS[parent])


def stars(o, parent):
    stamp(o, STARS, DETAIL_COLORS[parent])


def sheen(o, parent):
    for x, y in CELLS:
        if region(x, y) == "t" and (x - y) % 5 == 0:
            o[(x, y)] = blend(o[(x, y)], WHITE, 0.35)


def grain(o, parent):
    rmp = ramp(parent)
    for x, y in CELLS:
        if region(x, y) != "o" and (x * 5 + y * 3) % 7 == 0:
            o[(x, y)] = blend(o[(x, y)], rmp[1] if (x + y) % 2 else rmp[4], 0.55)


DETAILS = {"rim": rim, "underglow": underglow, "stripes": flame_bands, "ice_crystal": ice_crystal, "horns": horns,
           "veins": veins, "stars": stars, "sheen": sheen, "grain": grain}
# drawn in this order, so outlines and crystals go on top of patterns on the face
ORDER = ["grain", "sheen", "stripes", "stars", "veins", "horns", "underglow", "rim", "ice_crystal"]


def details(o, alloy):
    found = [(PARENTS[p][2], p) for p in alloy.parents if PARENTS[p][2]]
    for kind, parent in sorted(found, key=lambda f: ORDER.index(f[0])):
        DETAILS[kind](o, parent)


def alloys():
    from alloy_defs import ALLOYS
    return {a.id: a for a in ALLOYS}


def tint(alloy_id):
    """The color layer 0 (the vanilla ingot, only seen if our texture is missing) is tinted: its parents' top faces."""
    ramps = [ramp(p) for p in alloys()[alloy_id].parents]
    return "%02X%02X%02X" % mix([r[3] for r in ramps], [1] * len(ramps))


def overlay(alloy_id):
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for (x, y), c in paint(alloys()[alloy_id]).items():
        img.putpixel((x, y), tuple(c) + (255,))
    return img


# ---- the storage block ----

RIVETS = {(3, 3), (12, 3), (3, 12), (12, 12)}


def block_shade(x, y):
    """A metal block: a bevelled frame (light top and left, dark bottom and right), a recessed rim and a brushed
    panel with a rivet in each corner."""
    if x in (0, 15) or y in (0, 15):
        return 4.4 if (y == 0 or x == 0) and not (x == 15 or y == 15) else 0.6
    if x in (1, 14) or y in (1, 14):
        return 1.4 if (y == 1 or x == 1) and not (x == 14 or y == 14) else 3.6
    if (x, y) in RIVETS:
        return 5.0
    if (x - 1, y - 1) in RIVETS:
        return 1.8
    brushed = ((x * 7 + y * 13) % 5) / 5.0 - 0.4       # fine diagonal brushing, the same on every block
    return 2.9 + 0.35 * brushed + (0.4 if y < 6 else 0.0)


def block(alloy_id):
    """The alloy block: the same colour flow as its ingot (corner to corner through every metal), on a metal block."""
    alloy = alloys()[alloy_id]
    ramps = [ramp(p) for p in alloy.parents]
    n = len(ramps)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    for y in range(16):
        for x in range(16):
            i = block_shade(x, y)
            if n == 1:
                c = shade(ramps[0], i)
            else:
                t = (x + (15 - y)) / 30 * (n - 1)
                k = min(int(t), n - 2)
                f = t - k
                f = f * f * (3 - 2 * f)
                c = mix([shade(ramps[k], i), shade(ramps[k + 1], i)], [1 - f, f])
            img.putpixel((x, y), tuple(c) + (255,))
    return img


def write_all(ns="silentcrossroads"):
    out = os.path.join(ROOT, f"assets/{ns}/textures/item/alloy")
    os.makedirs(out, exist_ok=True)
    blocks = os.path.join(ROOT, f"assets/{ns}/textures/block/alloy")
    os.makedirs(blocks, exist_ok=True)
    for alloy_id in alloys():
        overlay(alloy_id).save(os.path.join(out, f"{alloy_id}.png"))
        block(alloy_id).save(os.path.join(blocks, f"{alloy_id}.png"))


def preview(path, ids=None, scale_=10, cols=6):
    """A sheet of the ingots as they look in game, enlarged, on the inventory gray."""
    ids = ids or list(alloys())
    cols = min(cols, len(ids))
    sheet = Image.new("RGBA", (cols * 18 * scale_, ((len(ids) + cols - 1) // cols) * 18 * scale_), (139, 139, 139, 255))
    for n, alloy_id in enumerate(ids):
        sheet.alpha_composite(overlay(alloy_id).resize((16 * scale_, 16 * scale_), Image.NEAREST),
                              ((n % cols) * 18 * scale_ + scale_, (n // cols) * 18 * scale_ + scale_))
    sheet.save(path)


if __name__ == "__main__":
    write_all()
    if len(sys.argv) > 1:
        preview(sys.argv[1])
