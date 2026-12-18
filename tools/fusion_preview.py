"""Shows what the game builds for each alloy ingot (AlloyFusionSource.java does the same at load time).

It reads the parent metals' textures from the mod jars in the folders you give, so you can see the alloys without
starting the game. Nothing is written into the mod.

    python3 -I tools/fusion_preview.py preview.png path/to/mods [more/mods ...]
"""
import bisect
import colorsys
import glob
import io
import os
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402

from alloy_art import mix  # noqa: E402
from alloy_defs import ALLOYS, DRAWN, FUSION_STYLE  # noqa: E402
import alloy_art  # noqa: E402
from alloy_palettes import FUSION_DETAILS, NON_INGOT, TEXTURES  # noqa: E402


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def textures(folders):
    found = {}
    wanted = {f"assets/{t.split(':')[0]}/textures/{t.split(':')[1]}.png": p for p, t in TEXTURES.items()}
    for folder in folders:
        for jar in glob.glob(os.path.join(folder, "*.jar")):
            try:
                z = zipfile.ZipFile(jar)
            except zipfile.BadZipFile:
                continue
            for name in set(z.namelist()) & set(wanted):
                im = Image.open(io.BytesIO(z.read(name))).convert("RGBA")
                w = im.width
                im = im.crop((0, 0, w, w)).resize((16, 16), Image.NEAREST) if w != 16 or im.height != 16 else im
                found[wanted[name]] = im
    return found


def base_texture(name):
    """A texture that no mod jar here holds (the vanilla iron ingot): drawn from a luminance dump, if there is one."""
    lum_path = os.environ.get("IRON_LUM", "/tmp/iron_lum.txt")
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    if os.path.exists(lum_path):
        for y, line in enumerate(l for l in open(lum_path) if l.strip()):
            for x, c in enumerate(line.split()):
                if c != "....":
                    v = int(c[:2], 16)
                    im.putpixel((x, y), (v, v, v, int(c[2:], 16)))
    return im


def mask(im, parent):
    d = FUSION_DETAILS.get(parent)
    out = set()
    if not d:
        return out
    for y in range(16):
        for x in range(16):
            c = im.getpixel((x, y))
            if c[3] <= 200:
                continue
            _, s, v = colorsys.rgb_to_hsv(*[q / 255 for q in c[:3]])
            for r in d["rules"]:
                b = r.get("box")
                if b and not (b[0] <= x <= b[2] and b[1] <= y <= b[3]):
                    continue
                if s < r.get("min_sat", 0) or v < r.get("min_val", 0) or lum(c) < r.get("min_lum", 0):
                    continue
                out.add((x, y))
                break
    return out


def fuse(alloy, ims):
    if alloy.id in DRAWN:
        return alloy_art.overlay(alloy.id)
    ps = list(alloy.parents)
    masks = {p: mask(ims[p], p) for p in ps}
    masks["__base__"] = set()
    st = FUSION_STYLE.get(alloy.id, {})
    base_p = st.get("base") or next((p for p in ps if p not in NON_INGOT), ps[0])
    if "base_texture" in st:
        ims = dict(ims)
        ims["__base__"] = base_texture(st["base_texture"])
        base_p = "__base__"
    color_ps = st.get("colors", ps)
    top = st.get("max_shade", 1.0)
    base = ims[base_p]
    cells = [(x, y) for y in range(16) for x in range(16) if base.getpixel((x, y))[3] > 200]
    lums = sorted(lum(base.getpixel(c)) for c in cells)

    def rank(c):
        return bisect.bisect_left(lums, lum(base.getpixel(c))) / max(1, len(lums) - 1)

    def shade_rank(c):
        return rank(c) * top

    def ramp(p):
        px = sorted((ims[p].getpixel((x, y))[:3] for y in range(16) for x in range(16)
                     if ims[p].getpixel((x, y))[3] > 200 and (x, y) not in masks[p]), key=lum)
        def f(q):
            i = min(len(px) - 1, max(0, int(q * (len(px) - 1))))
            w = px[max(0, i - 1): i + 2]
            return tuple(sum(c[k] for c in w) // len(w) for k in range(3))
        return f

    ramps = [ramp(p) for p in color_ps]
    along = [c[0] - 0.35 * c[1] for c in cells]
    lo, hi = min(along), max(along)
    n = len(color_ps)
    out = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for c in cells:
        if c in masks[base_p]:
            out.putpixel(c, base.getpixel(c))
            continue
        q = shade_rank(c)
        t = ((c[0] - 0.35 * c[1]) - lo) / (hi - lo) * (n - 1) if n > 1 else 0
        k = min(int(t), n - 2) if n > 1 else 0
        f = t - k
        f = f * f * (3 - 2 * f)
        col = mix([ramps[k](q), ramps[k + 1](q)], [1 - f, f]) if n > 1 else ramps[0](q)
        out.putpixel(c, tuple(col) + (255,))
    for p in st.get("details", ps):
        d = FUSION_DETAILS.get(p)
        if p == base_p or not d:
            continue
        if p in st.get("as_rim", []) or p in st.get("rainbow_rim", []):
            d = dict(d, mode="rim")
        im = ims[p]
        if d["mode"] == "rim":
            rainbow = p in st.get("rainbow_rim", [])
            if rainbow:      # its colors by hue, running along the bar: a rainbow outline
                cols = sorted({im.getpixel(m)[:3] for m in masks[p]}, key=lambda c: colorsys.rgb_to_hsv(*[q / 255 for q in c])[0])
            else:
                cols = sorted((im.getpixel(m)[:3] for m in masks[p]), key=lum)
            for x, y in cells:
                if cols and any(not (0 <= x + dx < 16 and 0 <= y + dy < 16) or base.getpixel((x + dx, y + dy))[3] <= 200
                                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    if rainbow:
                        t = ((x - 0.35 * y) - lo) / (hi - lo)
                        out.putpixel((x, y), cols[min(len(cols) - 1, int(t * (len(cols) - 1)))] + (255,))
                    else:
                        out.putpixel((x, y), cols[min(len(cols) - 1, int((0.35 + 0.65 * rank((x, y))) * (len(cols) - 1)))] + (255,))
        else:
            for m in masks[p]:
                if base.getpixel(m)[3] > 200 or d.get("protrude"):
                    out.putpixel(m, im.getpixel(m)[:3] + (255,))
            if d.get("protrude"):
                for y in range(16):
                    for x in range(16):
                        if (im.getpixel((x, y))[3] > 200 and base.getpixel((x, y))[3] <= 200 and out.getpixel((x, y))[3] <= 200
                                and any((x + dx, y + dy) in masks[p] for dx in (-1, 0, 1) for dy in (-1, 0, 1))):
                            out.putpixel((x, y), im.getpixel((x, y))[:3] + (255,))
    return out


def sheet(path, folders, ids=None, scale=7, with_parents=True):
    ims = textures(folders)
    alloys = [a for a in ALLOYS if (not ids or a.id in ids) and all(p in ims for p in a.parents)]
    W, G = 16 * scale, 6
    rows = (len(alloys) + 1) // 2
    colw = (5 * (W + G) + 30) if with_parents else (W + G)
    img = Image.new("RGBA", (2 * colw, rows * (W + G) + G), (139, 139, 139, 255))
    for i, a in enumerate(alloys):
        ox, oy = (i // rows) * colw + G, (i % rows) * (W + G) + G
        img.alpha_composite(fuse(a, ims).resize((W, W), Image.NEAREST), (ox, oy))
        if with_parents:
            for k, p in enumerate(a.parents):
                img.alpha_composite(ims[p].resize((W // 2, W // 2), Image.NEAREST), (ox + W + 14 + k * (W // 2 + 4), oy + W // 4))
    img.save(path)
    return [a.id for a in alloys]


if __name__ == "__main__":
    print(sheet(sys.argv[1], sys.argv[2:]))
