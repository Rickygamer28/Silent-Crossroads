"""Generates Silent Crossroads' own Metalworks casts for add-on gear parts: every ReverieGear main part and the
Silent Gear: Shuriken blade. For each cast it writes the cast-making recipe (pour molten steel over the part, as
Silent Gear Metalworks does for its own casts), the part-casting recipe (molten metal into the cast makes the part,
from any castable Silent Gear material), the item model, a texture, lang and tags, and CastData.java, the list the
mod registers the cast items from. The casts only exist when Silent Gear Metalworks and the part's mod are loaded.

Run: python3 tools/casts.py
"""
import json
import os
import random

from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
JAVA = os.path.join(ROOT, "..", "java", "io", "github", "rickygamer28", "silentcrossroads", "compat", "metalworks")
NS = "silentcrossroads"
SGM, PMW, RG, SHURIKEN = "sgearmetalworks", "productivemetalworks", "reveriegear", "sg_addon_shuriken"
FIXES = "reverie_gear_fixes"   # also adds casts for ReverieGear; when it is present its cast-making wins
CAST_STEEL = 360               # mB of molten steel to make a cast, the same as Silent Gear Metalworks' casts

# (weapon / gear type id, part item, main material count, silhouette). Read from the ReverieGear 1.3.3 jar.
REVERIE = [
    ("ancient_spear", "ancient_spear_head", 2, "spear"), ("annihilator", "annihilator_blade", 3, "greatblade"),
    ("astrape", "astrape_blade", 3, "blade"), ("autoloader_crossbow", "autoloader_crossbow_limb", 3, "limb"),
    ("boomerang", "boomerang_blade", 4, "boomerang"), ("brontes", "brontes_head", 2, "hammer"),
    ("cane", "cane_head", 2, "orb"), ("ceraunus", "ceraunus_blade", 2, "blade"),
    ("cursed_bow", "cursed_bow_limb", 2, "limb"), ("deliverance_scythe", "deliverance_scythe_blade", 3, "scythe"),
    ("erosion_scepter", "erosion_scepter_head", 2, "orb"), ("flamberge", "flamberge_blade", 2, "wavy"),
    ("flame_bulwark", "flame_bulwark_plate", 3, "shield"), ("furioso", "furioso_blade", 3, "blade"),
    ("gale_spinner", "gale_spinner_blade", 4, "spinner"), ("greatsword", "greatsword_blade", 3, "greatblade"),
    ("hex_staff", "hex_staff_head", 2, "orb"), ("incinerator", "incinerator_blade", 2, "blade"),
    ("infernal_forge", "infernal_forge_head", 3, "hammer"), ("lightning_spike", "lightning_spike_blade", 3, "blade"),
    ("lunge_spear", "lunge_spear_tip", 1, "spear"), ("magic_scythe", "magic_scythe_blade", 3, "scythe"),
    ("meat_shredder", "meat_shredder_blade", 3, "saw"), ("mode_pickaxe", "mode_pickaxe_head", 5, "pick"),
    ("pump_charge_shotgun", "pump_charge_shotgun_barrel", 4, "barrel"), ("scythe", "scythe_blade", 3, "scythe"),
    ("seeking_bow", "seeking_bow_limb", 3, "limb"), ("soul_spear", "soul_spear_blade", 3, "spear"),
    ("spellbook", "spellbook_cover", 3, "book"), ("staff", "staff_head", 2, "orb"),
    ("summon_sword", "summon_sword_blade", 3, "blade"), ("sundering_anchor", "sundering_anchor_blade", 3, "anchor"),
    ("tiansha_star_blade", "tiansha_star_blade_blade", 4, "star"), ("tidal_claws", "tidal_claws_blade", 3, "claws"),
    ("tyrving", "tyrving_blade", 2, "blade"), ("unwinding_chaos_staff", "unwinding_chaos_staff_head", 2, "orb"),
    ("void_assault_shoulder_weapon", "void_assault_shoulder_weapon_head", 3, "barrel"),
    ("weight_of_worlds", "weight_of_worlds_blade", 4, "greatblade"), ("whip", "whip_head", 5, "whip"),
    ("wide_excavator", "wide_excavator_head", 5, "excavator"), ("yoyos", "yoyos_head", 5, "yoyo"),
]
ARMOR_COUNTS = {"helmet": 5, "chestplate": 8, "leggings": 7, "boots": 4}
for _set, _suffix in (("heavy", "plate"), ("malignant_stronghold", "plate"), ("monk", "plate"),
                      ("ranger", "plate"), ("soul_hunter", "plate"), ("summoner", "plate"),
                      ("traveler", "plate"), ("robe", "fabric")):
    for _piece, _count in ARMOR_COUNTS.items():
        if _set == "soul_hunter":   # its chestplate and leggings are lighter
            _count = {"chestplate": 7, "leggings": 5}.get(_piece, _count)
        REVERIE.append((f"{_set}_{_piece}", f"{_set}_{_piece}_{_suffix}", _count, _piece))

# Silhouettes, 12x12, cut through the cast plate.
SHAPES = {
    "blade": [
        "..........XX", ".........XXX", "........XXX.", ".......XXX..", "......XXX...", ".....XXX....",
        "....XXX.....", "...XXX......", "..XXX.......", ".XXX........", "XXX.........", ".X.........."],
    "greatblade": [
        ".........XXX", "........XXXX", ".......XXXX.", "......XXXX..", ".....XXXX...", "....XXXX....",
        "...XXXX.....", "..XXXX......", ".XXXX.......", "XXXX........", "XXX.........", ".X.........."],
    "wavy": [
        "..........XX", "........XXXX", "........XXX.", "......XXXX..", "......XXX...", "....XXXX....",
        "....XXX.....", "..XXXX......", "..XXX.......", ".XXX........", "XXX.........", ".X.........."],
    "saw": [
        "........X.XX", ".......XXXXX", "......X.XXX.", ".....XXXXX..", "....X.XXX...", "...XXXXX....",
        "..X.XXX.....", ".XXXXX......", "..XXX.......", ".XXX........", "XXX.........", ".X.........."],
    "spear": [
        ".....XX.....", "....XXXX....", "....XXXX....", "...XXXXXX...", "...XXXXXX...", "...XXXXXX...",
        "....XXXX....", ".....XX.....", ".....XX.....", "....XXXX....", ".....XX.....", ".....XX....."],
    "scythe": [
        "............", "...XXXXXX...", ".XXXXXXXXXX.", "XXXX....XXXX", "XX........XX", "X..........X",
        "X...........", "............", "............", "............", "............", "............"],
    "orb": [
        "....XXXX....", "..XXXXXXXX..", "..XX....XX..", ".XX..XX..XX.", ".XX.XXXX.XX.", ".XX.XXXX.XX.",
        ".XX..XX..XX.", "..XX....XX..", "..XXXXXXXX..", "....XXXX....", ".....XX.....", ".....XX....."],
    "hammer": [
        "............", "............", ".XXXXXXXXXX.", "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX",
        "XXXXXXXXXXXX", ".XXXXXXXXXX.", ".....XX.....", ".....XX.....", "............", "............"],
    "anchor": [
        ".....XX.....", "....XXXX....", ".....XX.....", ".....XX.....", ".....XX.....", ".....XX.....",
        "X....XX....X", "XX...XX...XX", ".XX..XX..XX.", "..XXXXXXXX..", "...XXXXXX...", "............"],
    "pick": [
        "............", "..XXXXXXXX..", "XXXXXXXXXXXX", "XXX..XX..XXX", "XX...XX...XX", "X....XX....X",
        ".....XX.....", "............", "............", "............", "............", "............"],
    "excavator": [
        "............", "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX", ".XXXXXXXXXX.",
        "..XXXXXXXX..", ".....XX.....", ".....XX.....", "............", "............", "............"],
    "boomerang": [
        "............", ".....XX.....", "....XXXX....", "...XXXXXX...", "..XXX..XXX..", ".XXX....XXX.",
        "XXX......XXX", "XX........XX", "............", "............", "............", "............"],
    "spinner": [
        "..XXX.......", "...XXX......", "....XXX..XX.", ".....XXXXXX.", "XX..XXXXXXX.", "XXXXXXXXXX..",
        "..XXXXXXXXXX", ".XXXXXXX..XX", ".XXXXXX.....", "......XXX...", ".......XXX..", "........XXX."],
    "star": [
        ".....XX.....", ".....XX.....", "....XXXX....", "....XXXX....", "XXXXXXXXXXXX", "XXXXX..XXXXX",
        "....XXXX....", "....XXXX....", ".....XX.....", ".....XX.....", "............", "............"],
    "drill": [
        "..........XX", ".........XXX", "........XXX.", ".......XXXX.", "......XXXX..", ".....XXXX...",
        "..XXXXXXX...", ".XXXXXXX....", "XXXXXXX.....", "XX.XXX......", "....XX......", ".....X......"],
    "drill_body": [
        "............", "..XXXXXXX...", ".XXXXXXXXX..", ".XXXXXXXXXX.", ".XXXXXXXXX..", "..XXXXXXX...",
        "....XXX.....", "....XXX.....", "...XXXX.....", "..XXXXXX....", "..XXXXXX....", "............"],
    "shuriken": [
        "XX..........", "XXX......XX.", ".XXX...XXXX.", "..XXXXXXXX..", "...XX..XX...", "...X....X...",
        "...XX..XX...", "..XXXXXXXX..", ".XXXX...XXX.", ".XX......XXX", "..........XX", "............"],
    "yoyo": [
        "....XXXX....", "..XXXXXXXX..", ".XXXXXXXXXX.", ".XXXXXXXXXX.", "XXXX....XXXX", "XXXX....XXXX",
        "XXXX....XXXX", "XXXX....XXXX", ".XXXXXXXXXX.", ".XXXXXXXXXX.", "..XXXXXXXX..", "....XXXX...."],
    "whip": [
        "....XXXX....", "..XX....XX..", ".X..XXXX..X.", ".X.X....X.X.", ".X.X..X.X.X.", ".X..XX..X.X.",
        "..X....X..X.", "...XXXX..X..", "........X...", ".......X....", "......X.....", ".....X......"],
    "claws": [
        "X...X...X...", "XX..XX..XX..", ".XX..XX..XX.", "..XX..XX..XX", "..XX..XX..XX", "...X...X...X",
        "............", "XXXXXXXXXX..", "XXXXXXXXXX..", "............", "............", "............"],
    "limb": [
        ".........XX.", ".......XXX..", "......XX....", ".....XX.....", "....XX......", "....XX......",
        "....XX......", "....XX......", ".....XX.....", "......XX....", ".......XXX..", ".........XX."],
    "barrel": [
        "............", "............", ".........XXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX",
        ".........XXX", "...XX.......", "...XX.......", "...XX.......", "............", "............"],
    "shield": [
        "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX", "XXXXXXXXXXXX", ".XXXXXXXXXX.",
        ".XXXXXXXXXX.", "..XXXXXXXX..", "...XXXXXX...", "....XXXX....", ".....XX.....", "............"],
    "book": [
        "............", ".XXXXXXXX.X.", ".XXXXXXXX.X.", ".XXX..XXX.X.", ".XX....XX.X.", ".XX....XX.X.",
        ".XXX..XXX.X.", ".XXXXXXXX.X.", ".XXXXXXXX.X.", ".XXXXXXXX.X.", "............", "............"],
    "helmet": [
        "............", "............", "...XXXXXX...", ".XXXXXXXXXX.", "XXXXXXXXXXXX", "XXXXXXXXXXXX",
        "XXX......XXX", "XXX......XXX", "XX........XX", "............", "............", "............"],
    "chestplate": [
        "XXX......XXX", "XXXX....XXXX", "XXXXXXXXXXXX", ".XXXXXXXXXX.", "..XXXXXXXX..", "..XXXXXXXX..",
        "..XXXXXXXX..", "..XXXXXXXX..", "..XXXXXXXX..", "..XXXXXXXX..", "............", "............"],
    "leggings": [
        ".XXXXXXXXXX.", ".XXXXXXXXXX.", ".XXXXXXXXXX.", ".XXXX..XXXX.", ".XXX....XXX.", ".XXX....XXX.",
        ".XXX....XXX.", ".XXX....XXX.", ".XXX....XXX.", ".XXX....XXX.", "............", "............"],
    "boots": [
        "............", "............", "............", ".XXX....XXX.", ".XXX....XXX.", ".XXX....XXX.",
        ".XXX....XXX.", "XXXX...XXXX.", "XXXX..XXXXX.", "XXXX..XXXXX.", "............", "............"],
}


def write(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def cast_texture(shape, path):
    """A dark cast plate, lightly mottled, with the part's shape cut through it."""
    rnd = random.Random(shape)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                c = (38, 41, 46)
            elif x == 1 or y == 1:
                c = (74, 77, 83)            # lit inner bevel
            elif x == 14 or y == 14:
                c = (52, 55, 60)
            else:
                v = rnd.choice((0, 0, 0, -3, 3, -5))
                c = (64 + v, 67 + v, 72 + v)
            img.putpixel((x, y), c + (255,))
    rows = SHAPES[shape]
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == "X":
                img.putpixel((x + 2, y + 2), (0, 0, 0, 0))
    # a shadow under the top and left walls of the cut makes it read as a recess
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != "X":
                continue
            px, py = x + 2, y + 2
            for nx, ny in ((px + 1, py), (px, py + 1)):
                if img.getpixel((nx, ny))[3] and (ny - 2 >= 12 or nx - 2 >= 12 or rows[ny - 2][nx - 2] != "X"):
                    r, g, b, a = img.getpixel((nx, ny))
                    img.putpixel((nx, ny), (r + 16, g + 16, b + 16, a))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    img.save(path)


def title(s):
    return " ".join(w.capitalize() for w in s.split("_"))


def main():
    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    casts = []   # (cast id, mod, part item, gear type, count, shape)
    for gear, part, count, shape in REVERIE:
        casts.append((f"{gear}_cast", RG, f"{RG}:{part}", f"{RG}:{gear}", count, shape))
    casts.append(("shuriken_cast", SHURIKEN, f"{SHURIKEN}:shuriken_blade", f"{SHURIKEN}:shuriken", 1, "shuriken"))
    casts.append(("drill_head_cast", NS, f"{NS}:drill_head", f"{NS}:drill", 4, "drill"))   # our own drill
    casts.append(("drill_body_cast", NS, f"{NS}:drill_body", f"{NS}:drill", 2, "drill_body"))
    rod_parts = {"drill_body_cast"}   # casts of a rod-type part (the rest cast main parts)

    for d in ("recipe/cast_making", "recipe/part_casting"):
        full = os.path.join(ROOT, f"data/{NS}", d)
        if os.path.isdir(full):
            for f in os.listdir(full):
                os.remove(os.path.join(full, f))

    tex = os.path.join(ROOT, f"assets/{NS}/textures/item/cast")
    if os.path.isdir(tex):
        for f in os.listdir(tex):
            os.remove(os.path.join(tex, f))
    blueprints = {}

    for cast_id, mod, part, gear_type, count, shape in casts:
        cast = f"{NS}:{cast_id}"
        loaded = [{"type": "neoforge:mod_loaded", "modid": m} for m in (mod, SGM, PMW)]
        write(f"data/{NS}/recipe/cast_making/{cast_id}.json", {
            "neoforge:conditions": loaded + [{"type": "neoforge:not",
                                              "value": {"type": "neoforge:mod_loaded", "modid": FIXES}}],
            "type": f"{PMW}:item_casting", "cast": {"item": part}, "consume_cast": True,
            "fluid": {"amount": CAST_STEEL, "tag": "c:molten_steel"}, "result": {"id": cast, "count": 1}})
        write(f"data/{NS}/recipe/part_casting/{cast_id}.json", {
            "neoforge:conditions": loaded, "type": f"{SGM}:sg_gear_casting", "cast": {"item": cast},
            "consume_cast": False,
            "material": {"categories": ["casting"], "not_categories": ["infusing"], "gear_type": gear_type,
                         "part_type": "silentgear:rod" if cast_id in rod_parts else "silentgear:main"},
            "material_count": count, "result": {"id": part, "count": 1}})
        # each cast has its own texture: in game it's cut from the part's blueprint (CastShapeSource); this drawn
        # one is the fallback
        cast_texture(shape, os.path.join(ROOT, f"assets/{NS}/textures/item/cast/{cast_id}.png"))
        write(f"assets/{NS}/models/item/{cast_id}.json",
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/cast/{cast_id}"}})
        if mod == RG:
            gear = gear_type.split(":")[1]
            blueprints[cast_id] = f"{RG}:item/blueprint_{gear}"
        elif mod == NS:
            blueprints[cast_id] = f"{NS}:item/blueprint_{cast_id[:-5].replace('_head', '')}"
        lang[f"item.{NS}.{cast_id}"] = f"{title(cast_id[:-5])} Cast"

    write(f"assets/{NS}/cast_shapes.json", {"casts": blueprints})
    values = [{"id": f"{NS}:{c[0]}", "required": False} for c in casts]
    write(f"data/{NS}/tags/item/casts.json", {"replace": False, "values": values})
    write(f"data/{SGM}/tags/item/casts.json", {"replace": False, "values": [f"#{NS}:casts"]})
    write(f"assets/{NS}/lang/en_us.json", lang)

    rows = ",\n".join(f'            new Entry("{c[0]}", "{c[1]}")' for c in casts)
    java = f"""package io.github.rickygamer28.silentcrossroads.compat.metalworks;

import java.util.List;

/** Generated by tools/casts.py. Do not edit by hand. The casts for add-on gear parts and the mod each needs. */
public final class CastData {{
    private CastData() {{}}

    public record Entry(String id, String mod) {{}}

    public static final List<Entry> CASTS = List.of(
{rows});
}}
"""
    with open(os.path.join(JAVA, "CastData.java"), "w") as f:
        f.write(java)
    print(len(casts), "casts,", len(SHAPES), "cast shapes")


if __name__ == "__main__":
    main()
