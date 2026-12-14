"""Silent Crossroads logo: the Gear Forge Controller (its own lit front and bracket overlay) on an original dark
brick base, rendered at an angle like a block in the inventory."""
import math, sys
from PIL import Image, ImageDraw
import os
TEX = os.path.join(os.path.dirname(__file__), "..", "..", "src/main/resources/assets/silentcrossroads/textures/block/")

def bricks():
    """Original 16x16 dark forge bricks: staggered rows, 3px bricks over 1px mortar."""
    im = Image.new("RGBA", (16, 16)); px = im.load()
    tones = [(58, 52, 62), (50, 45, 54), (64, 57, 66), (46, 42, 50), (55, 49, 58)]
    mortar = (24, 21, 28)
    for y in range(16):
        row = y // 4
        for x in range(16):
            if y % 4 == 3:
                px[x, y] = mortar + (255,); continue
            off = 4 if row % 2 else 0
            bx = (x + off) % 16
            if bx % 8 == 7:
                px[x, y] = mortar + (255,); continue
            brick = (row * 3 + (x + off) // 8) % len(tones)
            c = tones[brick]
            if y % 4 == 0: c = tuple(min(255, v + 12) for v in c)        # lit top edge of each brick
            if y % 4 == 2: c = tuple(max(0, v - 8) for v in c)           # shaded bottom row
            if (x * 7 + y * 13) % 11 == 0: c = tuple(max(0, v - 6) for v in c)  # speckle
            px[x, y] = c + (255,)
    return im

def face(*layers, shade=1.0, keep_last=False):
    out = Image.new("RGBA", (16, 16))
    for i, l in enumerate(layers):
        im = l.copy()
        if shade != 1.0 and not (keep_last and i == len(layers) - 1):
            p = im.load()
            for y in range(16):
                for x in range(16):
                    r, g, b, a = p[x, y]
                    if a: p[x, y] = (int(r * shade), int(g * shade), int(b * shade), a)
        out.alpha_composite(im)
    return out

def project(size, edge):
    c, s = math.cos(math.radians(30)), 0.5
    cx, cy = size / 2, size / 2 + edge * 0.02
    def P(x, y, z):  # cube coords 0..1 (y up) -> screen
        return (cx + (x - z) * edge * c, cy + (x + z) * edge * s - (y - 0.5) * edge * 1.0 - edge * 0.5 + edge * 0.5)
    return P

def put_face(canvas, tex, p00, p10, p01):
    """Map texture (u right, v down) so that (0,0)->p00, (16,0)->p10, (0,16)->p01."""
    ax, ay = (p10[0] - p00[0]) / 16, (p10[1] - p00[1]) / 16
    bx, by = (p01[0] - p00[0]) / 16, (p01[1] - p00[1]) / 16
    det = ax * by - bx * ay
    # inverse: screen -> texture
    ia, ib, ic = by / det, -bx / det, (bx * p00[1] - by * p00[0]) / det
    id_, ie, if_ = -ay / det, ax / det, (ay * p00[0] - ax * p00[1]) / det
    W, H = canvas.size
    warped = tex.transform((W, H), Image.AFFINE, (ia, ib, ic, id_, ie, if_), resample=Image.NEAREST)
    mask = Image.new("L", (W, H), 0)
    p11 = (p10[0] + p01[0] - p00[0], p10[1] + p01[1] - p00[1])
    ImageDraw.Draw(mask).polygon([p00, p10, p11, p01], fill=255)
    canvas.paste(warped, (0, 0), Image.composite(warped, Image.new("RGBA", (W, H)), mask).split()[3])

def render(size=512, edge=236, background=True):
    if background: edge = 200
    base = bricks()
    over = Image.open(TEX + "gear_forge_bricks_overlay.png").convert("RGBA")
    front = Image.open(TEX + "gear_forge_controller_front_on.png").convert("RGBA")
    top = face(base, over, shade=1.0)
    left = face(base, over, front, shade=0.8, keep_last=True)   # the lit front keeps its glow
    right = face(base, over, shade=0.6)
    canvas = Image.new("RGBA", (size, size))
    if background:
        d = ImageDraw.Draw(canvas)
        d.rounded_rectangle((6, 6, size - 7, size - 7), radius=84, fill=(30, 32, 50, 255), outline=(10, 10, 18, 255), width=10)
        # stepped warm glow behind the lit front (solid rings, no blending)
        for r, col in ((232, (44, 40, 60)), (212, (70, 50, 56)), (194, (104, 62, 46))):
            d.ellipse((size / 2 - r, size / 2 - r, size / 2 + r, size / 2 + r), fill=col + (255,))
    c, s = math.cos(math.radians(30)), 0.5
    cx, cy = size / 2, size / 2
    def P(x, y, z):
        return (cx + (x - z) * edge * c, cy + (x + z) * edge * s * 1.0 - y * edge - edge * 0.0 + edge * 0.0 - (edge * 0.5 - edge * s))
    # centre the cube vertically: top vertex P(0,1,0), bottom vertex P(1,0,1)
    top_y, bot_y = P(0, 1, 0)[1], P(1, 0, 1)[1]
    shift = (size - (top_y + bot_y)) / 2
    Q = lambda x, y, z: (P(x, y, z)[0], P(x, y, z)[1] + shift)
    # top face (y=1): u along x, v along z, seen from above: (0,0)=back corner
    put_face(canvas, top, Q(0, 1, 0), Q(1, 1, 0), Q(0, 1, 1))
    # left face (z=1), facing the viewer on the left: u along x, v down
    put_face(canvas, left, Q(0, 1, 1), Q(1, 1, 1), Q(0, 0, 1))
    # right face (x=1): u from z=1 to z=0, v down
    put_face(canvas, right, Q(1, 1, 1), Q(1, 1, 0), Q(1, 0, 1))
    # crisp dark outline of the silhouette
    hexo = [Q(0, 1, 0), Q(1, 1, 0), Q(1, 0, 0), Q(1, 0, 1), Q(0, 0, 1), Q(0, 1, 1)]
    ImageDraw.Draw(canvas).line(hexo + [hexo[0]], fill=(10, 8, 16, 255), width=6, joint="curve")
    return canvas

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "src/main/resources/silentcrossroads_logo.png"
    render().save(out)
