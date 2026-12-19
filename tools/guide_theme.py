"""Draws the Silent Crossroads Guide's own look: the book GUI, the crafting frames, the page filler and the book item.

  python3 tools/guide_theme.py

Everything is drawn here from scratch (no Patchouli art is copied). Only the sprite positions follow Patchouli's
texture layout, which its GUI code reads from fixed coordinates:
  book 0,0 272x180 . nameplate 0,180 140x31 . separator 140,180 110x3 . search bar 140,183 99x14 . lock 250,180 16x16
  markers 140/148/156,197 8x8 . arrows 272,0 / 272,10 18x10 (+18 hovered) . back 308,0 18x9 (+18)
  small arrows 272,20 / 272,27 5x7 (+5) . icons 308,9 / 308,20 / 308,31 / 330,9 / 330,20 / 330,31 11x11 (+11)
  bookmarks 272,160 / 272,170 13x10 (+13) . picture frame 405,149 106x106
The theme: a smith's ledger. Blued steel covers with copper rivets and corner plates, a molten seam down the spine,
warm grey pages with a faint crossroads mark, copper-orange hover states.
"""
import math
import os

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "..", "src", "main", "resources", "assets", "silentcrossroads", "textures")

# ---------------------------------------------------------------- palette
STEEL = [(10, 12, 17), (22, 27, 36), (33, 40, 52), (46, 55, 70), (63, 75, 94), (88, 103, 126), (124, 140, 162)]
COPPER = [(58, 24, 10), (96, 42, 16), (140, 66, 26), (190, 98, 42), (229, 140, 66), (252, 190, 116), (255, 232, 182)]
PAPER = (240, 233, 217)
INK = (52, 46, 40)


def hash01(x, y, seed=0):
    n = (x * 374761393 + y * 668265263 + seed * 2147483647) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self, w, h):
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()
        self.w, self.h = w, h

    def put(self, x, y, c, a=255):
        if 0 <= x < self.w and 0 <= y < self.h:
            if a >= 255 or len(c) == 4:
                self.px[x, y] = (*c[:3], a if len(c) == 3 else c[3])
            else:
                old = self.px[x, y]
                if old[3] == 0:
                    self.px[x, y] = (*c, a)
                else:
                    t = a / 255
                    self.px[x, y] = (*mix(old[:3], c, t), max(old[3], a))

    def rect(self, x, y, w, h, c, a=255):
        for j in range(y, y + h):
            for i in range(x, x + w):
                self.put(i, j, c, a)

    def sprite(self, x, y, rows, pal):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal:
                    self.put(x + i, y + j, pal[ch])


def rivet(cv, x, y, big=False):
    """A copper rivet head centred on x, y."""
    if big:
        cv.sprite(x - 2, y - 2, [".oOo.", "oHhso", "Ohsso", "ossSo", ".oOo."],
                  {"o": COPPER[0], "O": COPPER[1], "H": COPPER[6], "h": COPPER[5], "s": COPPER[3], "S": COPPER[2]})
    else:
        cv.sprite(x - 1, y - 1, ["Hs ", "sSo", " oO"],
                  {"H": COPPER[5], "s": COPPER[3], "S": COPPER[2], "o": COPPER[1], "O": COPPER[0]})


# ---------------------------------------------------------------- the book
def crossroads_mark(cv, cx, cy, r, strength):
    """A faint crossroads seal: a toothed ring, two roads crossing and a diamond where they meet."""
    for y in range(cy - r - 4, cy + r + 5):
        for x in range(cx - r - 4, cx + r + 5):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            ring = abs(d - r) < 1.2 or abs(d - (r - 4)) < 0.7
            tooth = r < d < r + 3.2 and math.cos(ang * 16) > 0.55
            road = d < r - 5 and (abs(dx - dy) < 2.6 or abs(dx + dy) < 2.6) and not (abs(dx - dy) < 0.6 or abs(dx + dy) < 0.6)
            diamond = abs(dx) + abs(dy) < 6
            if ring or tooth or road or diamond:
                old = cv.px[x, y]
                cv.px[x, y] = (*mix(old[:3], (120, 96, 72), strength), 255)


def book(cv):
    W, H, F = 272, 180, 7  # size, frame
    spine = 136
    # pages: warm grey paper, slight grain, darker towards the edges and the spine
    for y in range(F, H - F):
        for x in range(F, W - F):
            n = hash01(x // 2, y // 2, 1) * 0.6 + hash01(x, y, 2) * 0.4
            edge = min(x - F, W - F - 1 - x, y - F, H - F - 1 - y)
            gutter = abs(x + 0.5 - spine)
            shade = 0.0
            shade += max(0, 6 - edge) * 0.018
            shade += max(0, 9 - gutter) ** 1.6 * 0.006
            shade += (n - 0.5) * 0.035
            c = mix(PAPER, (170, 154, 128), max(0, min(1, shade)))
            cv.put(x, y, c)
    # page stacks along the bottom and outer edges
    for x in range(F + 3, W - F - 3):
        if abs(x - spine) < 6:
            continue
        for k, y in enumerate((H - F - 2, H - F - 4)):
            cv.put(x, y, mix(cv.px[x, y][:3], (150, 132, 104), 0.45 - k * 0.15))
    for y in range(F + 3, H - F - 3):
        for k, x in enumerate((F + 1, F + 3, W - F - 2, W - F - 4)):
            cv.put(x, y, mix(cv.px[x, y][:3], (150, 132, 104), 0.4 if k % 2 == 0 else 0.22))
    crossroads_mark(cv, (F + spine) // 2, H // 2 + 4, 34, 0.075)
    crossroads_mark(cv, (spine + W - F) // 2, H // 2 + 4, 34, 0.075)
    # frame: blued steel, bevelled, rounded outer corners
    for y in range(H):
        for x in range(W):
            edge = min(x, W - 1 - x, y, H - 1 - y)
            if edge >= F:
                continue
            cr = 5
            cxp = min(max(x, cr), W - 1 - cr)
            cyp = min(max(y, cr), H - 1 - cr)
            if math.hypot(x - cxp, y - cyp) > cr + 0.3:
                continue
            if edge == 0 or math.hypot(x - cxp, y - cyp) > cr - 0.7:
                c = STEEL[0]
            elif edge == F - 1:
                c = STEEL[0]  # inner lip
            else:
                lit = (y < H / 2) * 0.5 + (x < W / 2) * 0.3
                c = STEEL[2 if edge in (1, 2) else 3] if lit > 0.4 else STEEL[2]
                if edge == 1:
                    c = STEEL[4] if (y <= 1 or x <= 1) else STEEL[1]
                c = mix(c, STEEL[1], hash01(x, y, 3) * 0.25)
            cv.put(x, y, c)
    # spine binding over the frame, top and bottom
    for y in list(range(0, F)) + list(range(H - F, H)):
        for x in range(spine - 3, spine + 3):
            if cv.px[x, y][3]:
                cv.put(x, y, STEEL[1] if x in (spine - 3, spine + 2) else STEEL[3])
    # molten seam down the spine
    for y in range(F, H - F):
        flick = 0.75 + 0.25 * math.sin(y * 0.37) * math.sin(y * 0.11 + 1.3)
        cv.put(spine - 1, y, mix(COPPER[2], COPPER[4], flick))
        cv.put(spine, y, mix(COPPER[3], COPPER[5], flick))
        cv.put(spine - 2, y, mix(cv.px[spine - 2, y][:3], COPPER[1], 0.85))
        cv.put(spine + 1, y, mix(cv.px[spine + 1, y][:3], COPPER[1], 0.85))
        for k in (3, 4, 5):  # warm glow onto the paper
            for x in (spine - k, spine - 1 + k):
                cv.put(x, y, mix(cv.px[x, y][:3], (236, 170, 110), 0.18 / (k - 1.6)))
    for y in range(F + 10, H - F - 6, 22):
        rivet(cv, spine, y)
    # corner plates
    plate = ["OOOOOOOOOO", "OHhhhhhsSO", "OhsSSSSSoO", "OhSo....  ", "OhSo      ", "OhSo      ",
             "OhSo      ", "OhSo      ", "OsoO      ", "OOO       "]
    pal = {"O": COPPER[0], "H": COPPER[6], "h": COPPER[5], "s": COPPER[3], "S": COPPER[2], "o": COPPER[1]}
    for flipx in (False, True):
        for flipy in (False, True):
            rows = plate
            if flipy:
                rows = rows[::-1]
            if flipx:
                rows = [r[::-1] for r in rows]
            x0 = W - len(rows[0]) - 1 if flipx else 1
            y0 = H - len(rows) - 1 if flipy else 1
            cv.sprite(x0, y0, rows, pal)
    # rivets along the frame
    for x in (40, 76, 112, 160, 196, 232):
        rivet(cv, x, 3)
        rivet(cv, x, H - 4)
    for y in (48, 90, 132):
        rivet(cv, 3, y)
        rivet(cv, W - 4, y)


# ---------------------------------------------------------------- small sprites
NORMAL = {"o": (32, 37, 47), "f": (205, 212, 222), "h": (244, 246, 250), "s": (142, 152, 168)}
HOVER = {"o": (78, 30, 8), "f": (236, 132, 48), "h": (255, 214, 140), "s": (184, 84, 28)}

ICONS = {
    # next page
    "arrow": ["      oo          ", "      ofo         ", " ooooooffo        ", " ohhhhhfffo       ",
              " offfffffffo      ", " osssssssfo       ", " ooooooofo        ", "      oso         ",
              "      oo          ", "                  "],
    # back to the previous screen: a hooked arrow
    "back": ["    oo            ", "   ofo   oooooo   ", "  offooooohhhhso  ", " offhhhhhhfffffso ",
             "  offfffffffffsso ", "   ofo ooooooosso ", "    oo      oooo  ", "                  ",
             "                  "],
    "small": [" o   ", " fo  ", " hfo ", " hffo", " sfo ", " so  ", " o   "],
    # the writer's quill
    "quill": ["        oo ", "       ohfo", "      ohfso", "     ohfso ", "    ohfso  ", "   ohfso   ",
              "  ohfso    ", "  osso     ", " oso       ", "oo         ", "           "],
    # settings: a cog
    "cog": ["    ooo    ", "  o ofo o  ", " ofoohhoofo", "  ohfffffo ", " ohfsoosfo ", "ofhfo  ofso",
            " ohfsoosfo ", "  ofsssso  ", " ofoossoofo", "  o oso o  ", "    ooo    "],
    # show or hide: an eye made of a gear-cut lens
    "eye": ["           ", "   ooooo   ", "  ohhhhfo  ", " ohfoooffo ", "ohfoshoofso", "offoshhofso",
            " ofsoooffo ", "  osssfso  ", "   ooooo   ", "           ", "           "],
    # resize: an anvil
    "anvil": ["           ", " ooooooooo ", "ohhhhhhhhfo", " offfffffso", "  osssssso ", "   osfso   ",
              "   osfso   ", "  ohfffso  ", " ohfffffso ", " ooooooooo ", "           "],
    # a finished task: a star burst of sparks
    "star": ["     o     ", "    ofo    ", " o  ohfo  o", " oo ohfooo ", "  oohhffo  ", "ooohhhfffoo",
             "  offffso  ", " oo osfooo ", " o  osfo  o", "    oso    ", "     o     "],
    # still to do: a crucible
    "crucible": ["           ", " o       o ", " ohoooooofo", " ohfffffffo", " ohfhhhhfso", " ohffffffso",
                 "  ohfffsso ", "  ohffssso ", "   ossso   ", "    ooo    ", "           "],
}


def icon(cv, x, y, name, pal, flip=False):
    rows = ICONS[name]
    if flip:
        rows = [r[::-1] for r in rows]
    cv.sprite(x, y, rows, pal)


def nameplate(cv):
    """0,180 140x31, drawn 8 px left of the book and 12 px down: a steel plate with copper trim and a folded tail."""
    x0, y0 = 0, 180
    for y in range(23):
        for x in range(140):
            point = 140 - 10 + abs(y - 11) * 0.9  # swallowtail cut on the right
            if x > point:
                continue
            if y == 0 or y == 22 or x >= point - 1:
                c = STEEL[0]
            elif y in (2, 20):
                c = COPPER[3] if y == 2 else COPPER[1]
            elif y == 1:
                c = STEEL[4]
            else:
                c = mix(STEEL[3], STEEL[2], (y - 3) / 17 + hash01(x, y, 5) * 0.12)
            cv.put(x0 + x, y0 + y, c)
    for x in (4, 126):
        rivet(cv, x0 + x, y0 + 11)
    # the fold that tucks behind the book
    for y in range(23, 31):
        for x in range(0, 9 - (y - 23)):
            cv.put(x0 + x, y0 + y, STEEL[1] if x < 7 - (y - 23) else STEEL[0])


def separator(cv):
    """140,180 110x3, drawn at 80% opacity under headings: a copper rule with a diamond in the middle."""
    x0, y0 = 140, 180
    for x in range(110):
        fade = min(1, min(x, 109 - x) / 18)
        cv.put(x0 + x, y0 + 1, COPPER[3], round(255 * fade))
        cv.put(x0 + x, y0 + 2, COPPER[1], round(150 * fade))
    for d in range(3):
        cv.put(x0 + 54 - d, y0 + 1, COPPER[5])
        cv.put(x0 + 55 + d, y0 + 1, COPPER[5])
    cv.put(x0 + 54, y0, COPPER[4])
    cv.put(x0 + 55, y0, COPPER[4])
    cv.put(x0 + 54, y0 + 2, COPPER[2])
    cv.put(x0 + 55, y0 + 2, COPPER[2])


def search_bar(cv):
    """140,183 99x14: a paper slip in a steel frame, with a magnifier on the left."""
    x0, y0 = 140, 183
    for y in range(14):
        for x in range(99):
            if y in (0, 13) or x in (0, 98):
                c = STEEL[1]
            elif y == 1 or x == 1:
                c = (190, 176, 150)
            elif y == 12 or x == 97:
                c = (214, 200, 174)
            else:
                c = mix(PAPER, (252, 247, 236), 0.6)
            cv.put(x0 + x, y0 + y, c)
    cv.sprite(x0 + 1, y0 + 1, [" ooo  ", "ohhfo ", "ohf so", "ofssso", " ooooo", "    oo", "     o"],
              {"o": STEEL[1], "h": (235, 240, 246), "f": (180, 196, 214), "s": (120, 138, 160)})


def lock(cv):
    cv.sprite(250 + 4, 180 + 2, ["  oooo  ", " oSSSSo ", " oS  So ", " oS  So ", "oooooooo", "ohhffsso",
                                 "ohfoofso", "ohfoofso", "offffsso", "osssssso", "oooooooo"],
              {"o": STEEL[0], "S": COPPER[3], "h": STEEL[6], "f": STEEL[5], "s": STEEL[4]})


def markers(cv):
    """140/148/156,197 8x8: new (red), unread (amber), done (green) as hex bolts."""
    glyphs = [["   ", " h ", " h ", " h ", "   ", " h "], [" hh", "  h", " h ", " h ", "   ", " h "],
              ["   ", "  h", " hh", "hh ", "h  ", "   "]]
    cols = [((70, 10, 10), (186, 36, 30), (240, 110, 90)), ((92, 46, 6), (226, 136, 30), (255, 214, 120)),
            ((10, 60, 24), (52, 168, 76), (160, 240, 150))]
    hexrow = ["  oooo  ", " offfso ", "offffsso", "offffsso", "offffsso", "osffssso", " osssso ", "  oooo  "]
    for i, (dark, mid, light) in enumerate(cols):
        x0 = 140 + i * 8
        cv.sprite(x0, 197, hexrow, {"o": dark, "f": mid, "s": mix(mid, dark, 0.45)})
        cv.sprite(x0 + 2, 198, [r.replace("h", "H") for r in glyphs[i]], {"H": light})


def bookmarks(cv):
    """272,160 plain and 272,170 add-a-bookmark, 13x10, hovered at +13: copper-tipped steel tabs."""
    tab = ["ooooooooooo  ", "offfffffffho ", "offfffffffffo", "osssssssssffo", "osssssssssffo", "osssssssssffo",
           "osssssssssfso", "oSSSSSSSSSsso", "ooooooooooso ", "          o  "]
    for hover in (0, 1):
        base = {"o": STEEL[0], "f": STEEL[4] if not hover else COPPER[4], "s": STEEL[3] if not hover else COPPER[3],
                "S": STEEL[2] if not hover else COPPER[2], "h": STEEL[6] if not hover else COPPER[6]}
        for v in (160, 170):
            cv.sprite(272 + 13 * hover, v, tab, base)
        plus = [" w ", "www", " w "]
        cv.sprite(272 + 13 * hover + 4, 173, plus, {"w": (250, 246, 236) if not hover else (255, 236, 200)})


def picture_frame(cv):
    """405,149 106x106: steel frame with copper corner rivets, hollow inside."""
    x0, y0, s = 405, 149, 106
    for y in range(s):
        for x in range(s):
            e = min(x, y, s - 1 - x, s - 1 - y)
            if e >= 3:
                continue
            c = STEEL[0] if e == 0 else (STEEL[4] if e == 1 and (x < s // 2 or y < s // 2) else STEEL[2])
            if e == 2:
                c = STEEL[1]
            cv.put(x0 + x, y0 + y, c)
    for cx, cy in ((1, 1), (s - 2, 1), (1, s - 2), (s - 2, s - 2)):
        rivet(cv, x0 + cx, y0 + cy, big=True)


def gui_texture():
    cv = Canvas(512, 256)
    book(cv)
    nameplate(cv)
    separator(cv)
    search_bar(cv)
    lock(cv)
    markers(cv)
    bookmarks(cv)
    picture_frame(cv)
    for hover, pal in ((0, NORMAL), (1, HOVER)):
        icon(cv, 272 + 18 * hover, 0, "arrow", pal)
        icon(cv, 272 + 18 * hover, 10, "arrow", pal, flip=True)
        icon(cv, 308 + 18 * hover, 0, "back", pal)
        icon(cv, 272 + 5 * hover, 20, "small", pal)
        icon(cv, 272 + 5 * hover, 27, "small", pal, flip=True)
        for (u, v), name in {(308, 9): "quill", (308, 20): "cog", (308, 31): "eye", (330, 9): "anvil",
                             (330, 20): "star", (330, 31): "crucible"}.items():
            icon(cv, u + 11 * hover, v, name, pal)
    return cv.im


# ---------------------------------------------------------------- crafting frames, filler, item
def slot(cv, x, y, w=24, h=24):
    """A recessed steel-rimmed slot; items draw inside at +4,+4."""
    for j in range(h):
        for i in range(w):
            e = min(i, j, w - 1 - i, h - 1 - j)
            if e == 0:
                c, a = STEEL[2], 230
            elif e == 1:
                c, a = (STEEL[1] if (i == 1 or j == 1) else STEEL[5]), 200
            else:
                continue
            cv.put(x + i, y + j, c, a)
    for j in range(2, h - 2):
        for i in range(2, w - 2):
            cv.put(x + i, y + j, (120, 100, 76), 34)


def flow_arrow(cv, x, y):
    cv.sprite(x, y, ["   oo    ", "   ofo   ", "oooohfo  ", "ohhhhffo ", "offffffso", "ossssfso ", "ooooofo  ",
                     "   oso   ", "   oo    "], {"o": COPPER[0], "h": COPPER[5], "f": COPPER[4], "s": COPPER[2]})


def crafting_texture():
    """Same frame positions as Patchouli's crafting.png, drawn anew."""
    cv = Canvas(128, 256)
    # 3x3 grid (0,0 100x62 is the crafting page's area): cells 19 px apart, rims on the shared lines
    for r in range(3):
        for c in range(3):
            x, y = 3 + c * 19, 3 + r * 19
            for j in range(20):
                for i in range(20):
                    e = min(i, j, 19 - i, 19 - j)
                    if e == 0:
                        cv.put(x + i, y + j, STEEL[2], 230)
                    elif e == 1:
                        cv.put(x + i, y + j, STEEL[1] if (i == 1 or j == 1) else STEEL[5], 170)
                    else:
                        cv.put(x + i, y + j, (120, 100, 76), 34)
    flow_arrow(cv, 65, 27)
    slot(cv, 77, 20)
    # shapeless: two crossed arrows
    cv.sprite(0, 64, ["  o    o   ", " ofo  ofo  ", "  oo oo    ", "   ofo     ", "  oo oo    ",
                      " ofo  ofo  ", "  o    o   "],
              {"o": COPPER[1], "f": COPPER[4]})
    # one input to one output (smelting and the like): 11,71 96x24
    slot(cv, 11, 71)
    flow_arrow(cv, 38, 79)
    flow_arrow(cv, 71, 79)
    slot(cv, 83, 71)
    # spotlight: a slot with rails either side, 0..66 x 102..128
    slot(cv, 21, 103)
    for x0, x1 in ((1, 15), (51, 65)):
        for x in range(x0, x1):
            cv.put(x, 114, COPPER[3], 220)
            cv.put(x, 115, COPPER[1], 200)
    for x in (16, 17, 18, 19, 46, 47, 48, 49):
        for y in range(111, 119):
            if x in (17, 18, 47, 48) and 112 <= y <= 117:
                cv.put(x, y, STEEL[4], 230)
    # smithing: template, base and addition stacked, 11,135 24x43; then arrows and the result
    for k in range(2):
        slot(cv, 11, 135 + k * 19, 24, 24 if k else 20)
    slot(cv, 11, 135, 24, 43)
    for j in (154,):
        for i in range(13, 33):
            cv.put(11 + i - 11, j, STEEL[2], 230)
    flow_arrow(cv, 38, 152)
    flow_arrow(cv, 71, 152)
    slot(cv, 83, 144)
    return cv.im


def filler_texture():
    """page_filler: shown on an empty page, 128x128 with the art at 21,17 86x94: the crossroads seal, larger."""
    cv = Canvas(128, 128)
    cx, cy, r = 64, 62, 36
    for y in range(128):
        for x in range(128):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            ring = abs(d - r) < 1.4 or abs(d - (r - 6)) < 0.8
            tooth = r < d < r + 5 and math.cos(ang * 16) > 0.5
            road = d < r - 7 and (abs(dx - dy) < 4 or abs(dx + dy) < 4) and not (abs(dx - dy) < 1 or abs(dx + dy) < 1)
            diamond = abs(dx) + abs(dy) < 9
            core = abs(dx) + abs(dy) < 5
            if core:
                cv.put(x, y, COPPER[4], 200)
            elif ring or tooth or road or diamond:
                cv.put(x, y, (110, 86, 62), 150 if (ring or tooth) else 110)
    for a in range(4):
        ang = math.pi / 4 + a * math.pi / 2
        rivet(cv, round(cx + math.cos(ang) * (r - 3)), round(cy + math.sin(ang) * (r - 3)))
    return cv.im


def item_texture():
    """The guide in your hand: a steel-bound book with page edges, copper corners and a small copper seal."""
    rows = ["                ",
            "  oooooooooo    ",
            " oHSsssssssCo   ",
            " oHSsssssssSoP  ",
            " oHSsssssssSoPP ",
            " oHSssscsssSoPP ",
            " oHSsscMcssSoPP ",
            " oHSscMmMcsSoPP ",
            " oHSsscMcssSoPP ",
            " oHSssscsssSoPP ",
            " oHSsssssssSoPP ",
            " oHSsssssssSoPP ",
            " oHCSSSSSSSCoPP ",
            "  ooooooooooPPp ",
            "    PPPPPPPPPp  ",
            "                "]
    pal = {"o": STEEL[0], "H": STEEL[2], "S": STEEL[3], "s": STEEL[4], "C": COPPER[4], "c": COPPER[2],
           "M": COPPER[4], "m": COPPER[6], "P": (232, 222, 198), "p": (176, 160, 130)}
    cv = Canvas(16, 16)
    cv.sprite(0, 0, rows, pal)
    for y in range(3, 12):  # a highlight down the cover
        cv.put(4, y, STEEL[5])
    return cv.im


def gear_forge_icon():
    """The Gear Forge's index icon: a steel basin with molten metal in it."""
    rows = ["                ",
            "                ",
            "                ",
            "  o          o  ",
            "  oS        So  ",
            "  oSooooooooSo  ",
            "  oSmMMMMMMmSo  ",
            "  oShMMMMMMhSo  ",
            "  oSsmmmmmmsSo  ",
            "  oSssssssssSo  ",
            "  oSSSSSSSSSSo  ",
            "  ooRoooooRooo  ",
            "  oSsssssssSSo  ",
            "  oSSSSSSSSSSo  ",
            "  oooooooooooo  ",
            "                "]
    pal = {"o": STEEL[0], "S": STEEL[3], "s": STEEL[4], "m": COPPER[3], "M": COPPER[5], "h": COPPER[6],
           "R": COPPER[2]}
    cv = Canvas(16, 16)
    cv.sprite(0, 0, rows, pal)
    return cv.im


def main():
    os.makedirs(os.path.join(TEX, "gui"), exist_ok=True)
    os.makedirs(os.path.join(TEX, "item"), exist_ok=True)
    gui_texture().save(os.path.join(TEX, "gui", "guide_book.png"))
    crafting_texture().save(os.path.join(TEX, "gui", "guide_crafting.png"))
    filler_texture().save(os.path.join(TEX, "gui", "guide_filler.png"))
    item_texture().save(os.path.join(TEX, "item", "guide_book.png"))
    gear_forge_icon().save(os.path.join(TEX, "gui", "guide_icon_gear_forge.png"))
    models = os.path.join(TEX, "..", "models", "item")
    os.makedirs(models, exist_ok=True)
    with open(os.path.join(models, "guide_book.json"), "w") as f:
        f.write('{\n  "parent": "minecraft:item/generated",\n  "textures": {"layer0": "silentcrossroads:item/guide_book"}\n}\n')
    print("guide theme: book, crafting, filler and item textures")


if __name__ == "__main__":
    main()
