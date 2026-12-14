"""Silent Crossroads logo, v3: Silent Gear's own pickaxe and sword item textures (MIT, SilentChaos512) at their real
16x16 size, tinted with two alloy colours the way the game tints them, crossed on a 24x24 canvas. Every pixel of the
image is the same size: the canvas is drawn at texture scale and enlarged as a whole."""
import math
from PIL import Image
import sys
T = sys.argv[1] if len(sys.argv) > 1 else "/tmp/sgtex/assets/silentgear/textures/item/"  # Silent Gear jar, extracted
N = 24
def lerp(a, b, t): return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))
def hexc(h): return ((h >> 16) & 255, (h >> 8) & 255, h & 255)

def layer(tool, name, tint=None, flow=None, boost=1.0):
    im = Image.open(f"{T}{tool}/{name}.png").convert("RGBA"); px = im.load()
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if not a: continue
            c = lerp(flow[0], flow[1], max(0, min(1, (x + 15 - y) / 26))) if flow else tint
            if c:
                px[x, y] = tuple(min(255, int(v * cc / 255 * boost)) for v, cc in zip((r, g, b), c)) + (a,)
    return im

def tool(kind, flow):
    out = Image.new("RGBA", (16, 16))
    for name, tint, fl, k in [("rod_generic_lc", hexc(0xA0703E), None, 1.15),
                              ("main_generic_hc", None, flow, 1.6),
                              ("guard_generic_hc", hexc(0xF2C862), None, 1.25),
                              ("binding_generic", hexc(0xF2ECDC), None, 1.0),
                              ("_highlight", None, None, 1.0)]:
        try: out.alpha_composite(layer(kind, name, tint, fl, k))
        except FileNotFoundError: pass
    return out

def make(second, out_path, ring=True):
    img = Image.new("RGBA", (N, N)); px = img.load()
    c0 = (N - 1) / 2
    # rounded square: slate, a little lighter at the top; a lighter two-tone disc behind the tools
    for y in range(N):
        for x in range(N):
            r = 4; cx = min(max(x, r), N - 1 - r); cy = min(max(y, r), N - 1 - r)
            if (x - cx) ** 2 + (y - cy) ** 2 > r * r + 1: continue
            col = lerp((44, 50, 78), (26, 28, 46), y / (N - 1))
            d = math.hypot(x - c0, y - c0)
            if d <= 9.6:
                col = (74, 84, 124) if d <= 8.4 else (58, 66, 100)
                if d <= 8.4 and (x - c0) + (y - c0) > 3:   # shaded lower-right half of the disc
                    col = (64, 73, 110)
            px[x, y] = col + (255,)
    # border
    for y in range(N):
        for x in range(N):
            if px[x, y][3] and any(not (0 <= x + dx < N and 0 <= y + dy < N) or px[x + dx, y + dy][3] == 0
                                   for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = (10, 10, 18, 255)
    pick = tool("pickaxe", (hexc(0x4CF2DA), hexc(0x5C8EFF))).transpose(Image.FLIP_LEFT_RIGHT)
    other = tool(second, (hexc(0xF7CF5C), hexc(0xA864F2)))
    tl = Image.new("RGBA", (N, N))
    tl.alpha_composite(other, (6, 3)); tl.alpha_composite(pick, (2, 3))
    # 1px dark outline round the tools
    tp = tl.load()
    for y in range(N):
        for x in range(N):
            if tp[x, y][3] == 0 and px[x, y][3] and any(0 <= x + dx < N and 0 <= y + dy < N and tp[x + dx, y + dy][3]
                                                         for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = (14, 12, 22, 255)
    img.alpha_composite(tl)
    big = img.resize((N * 21, N * 21), Image.NEAREST)
    canvas = Image.new("RGBA", (512, 512)); canvas.alpha_composite(big, (4, 4))
    canvas.save(out_path)

make("sword", "src/main/resources/silentcrossroads_logo.png", ring=False)
