"""Generates the Crossroads alloys from alloy_defs.py: material files, item tags, recipes, models, textures, lang and
the alloys.json list the mod reads to register the ingots. Run after add_metals.py and parts.py, before traits.py.
"""
import copy
import json
import os
import sys

import alloy_art

sys.path.insert(0, os.path.dirname(__file__))
from alloy_defs import ALLOYS, ENDGAME  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
NS = "silentcrossroads"
MATS = os.path.join(ROOT, f"data/{NS}/silentgear_materials")
TOP = "unobtainium_vibranium_alloy"  # the strongest material; alloys stay just under it

SCALED = ("durability", "attack_damage", "harvest_speed", "armor", "armor_toughness", "armor_durability",
          "magic_damage", "magic_armor", "ranged_damage")
STAGE_ORDER = "EMLX"


def load(mid):
    return json.load(open(os.path.join(MATS, f"{mid}.json")))


def write(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")


def tier_rank(mat):
    tier = mat["properties"].get("silentgear:main", {}).get("harvest_tier", {})
    return int(tier.get("level_hint", 0)) if isinstance(tier, dict) else 0


def num(v):
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


BONUS = {2: 1.05, 3: 1.08, 4: 1.10}  # more metals, more work: a bigger step over the best parent
BAND_SLACK = 1.05  # an alloy may pass the top of its tier band by this much, never more


def band_tops(tier_name):
    """The top of the add_metals.py ladder band for a harvest tier: {stat key: value}, or {} above netherite."""
    import add_metals
    band = add_metals.BAND_OF_TIER.get(tier_name)
    if not band:
        return {}
    dur, atk, speed, armor, tough = (hi for lo, hi in add_metals.LADDER[band])
    return {"durability": dur, "attack_damage": atk, "harvest_speed": speed, "armor": armor, "armor_toughness": tough}


def alloy_material(alloy):
    parents = [load(p) for p in alloy.parents]
    top = load(TOP)["properties"]["silentgear:main"]
    strong = max(parents, key=tier_rank)  # the first of the highest tier
    mat = copy.deepcopy(strong)
    main = mat["properties"]["silentgear:main"]
    mains = [p["properties"].get("silentgear:main", {}) for p in parents]
    import add_metals
    # parents on the endgame table (add_metals.TOP) are past every band, whatever their harvest tier
    endgame = any(p in add_metals.TOP for p in alloy.parents)
    caps = {} if endgame else band_tops(main.get("harvest_tier", {}).get("name"))
    bonus = BONUS[len(parents)]
    old_armor = num(main.get("armor")) or 0
    for key in SCALED:
        values = [num(m.get(key)) for m in mains]
        values = [v for v in values if v is not None]
        if num(main.get(key)) is None or not values:
            continue
        best = max(values) * bonus
        if key in caps:
            best = min(best, max(max(values), caps[key] * BAND_SLACK))
        cap = num(top.get(key))
        if cap and alloy.id not in ENDGAME:
            # held just under the top Allthemodium alloy, but never below its own strongest metal: an alloy of an
            # endgame metal (neutronium, crystal matrix, chaos heart, insanium) stays at least as good as that metal
            best = min(best, max(cap * 0.97, max(values)))
        main[key] = float(round(best)) if key in ("durability", "armor", "armor_durability", "magic_armor") \
            else round(best * 2) / 2
    main["enchantment_value"] = max(num(m.get("enchantment_value")) or 0 for m in mains)
    main["rarity"] = float(max(num(m.get("rarity")) or 0 for m in mains) + 5 * (len(parents) - 1))
    pieces = [k for k in ("armor/helmet", "armor/chestplate", "armor/leggings", "armor/boots") if k in main]
    if pieces and old_armor:
        total = sum(main[k] for k in pieces) or 1
        scaled = {k: main[k] * main["armor"] / total for k in pieces}
        rounded = {k: max(1, round(v)) for k, v in scaled.items()}
        diff = int(main["armor"] - sum(rounded.values()))
        for k in sorted(pieces, key=lambda k: -(scaled[k] % 1))[:abs(diff)]:
            rounded[k] += 1 if diff > 0 else -1
        for k in pieces:
            main[k] = float(rounded[k])
    for prop in mat["properties"].values():
        prop.pop("traits", None)
    mat["crafting"]["ingredient"] = {"tag": f"c:ingots/{alloy.id}"}
    # alloys melt and cast like any other metal, so Silent Gear Metalworks part casts take them too
    mat["crafting"]["categories"] = sorted(set(mat["crafting"].get("categories", [])) | {"metal", "casting"})
    cs = [rgb(p["display"]["color"]) for p in parents]   # parts show the blend of all its metals
    mat["display"]["color"] = "#FF" + "".join(f"{sum(c[i] for c in cs) // len(cs):02X}" for i in range(3))
    mat["display"]["name"] = {"translate": f"material.{NS}.{alloy.id}"}
    return mat, parents


def rgb(hexcolor):
    h = hexcolor.lstrip("#")[-6:]
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def molten_of(ingredient):
    """The Foundry fluid tag a parent melts into, from the melting recipes add_metals.py wrote."""
    tag = ingredient.get("tag")
    for f in sorted(os.listdir(os.path.join(ROOT, f"data/{NS}/recipe/melting"))):
        r = json.load(open(os.path.join(ROOT, f"data/{NS}/recipe/melting", f)))
        if r["ingredient"].get("tag") == tag:
            return "c:" + r["result"][0]["id"].split(":", 1)[1]  # its common fluid tag, c:molten_<metal>
    from alloy_defs import EXTERNAL_MOLTEN
    if tag in EXTERNAL_MOLTEN:
        return "c:molten_" + tag.split("/")[-1]
    raise SystemExit(f"no molten metal for {tag}")


def main():
    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    listing = []
    for alloy in ALLOYS:
        mat, parents = alloy_material(alloy)
        write(f"data/{NS}/silentgear_materials/{alloy.id}.json", mat)
        item = f"{NS}:{alloy.id}_ingot"
        write(f"data/c/tags/item/ingots/{alloy.id}.json", {"replace": False, "values": [{"id": item, "required": False}]})
        conditions = [{"type": "neoforge:mod_loaded", "modid": m} for m in alloy.mods]
        # with Productive Metalworks the Gear Forge makes it instead (add_metals.py writes those recipes)
        conditions.append({"type": "neoforge:not", "value": {"type": "neoforge:mod_loaded", "modid": "productivemetalworks"}})
        ings = [p["crafting"]["ingredient"] for p in parents]
        write(f"data/{NS}/recipe/alloy/{alloy.id}.json", {
            "neoforge:conditions": conditions, "type": "minecraft:crafting_shapeless", "category": "misc",
            "ingredients": [ing for ing in ings for _ in range(2)] + [{"item": alloy.catalyst}],
            "result": {"id": item, "count": len(parents)}})
        # one layer: the alloy's texture, which the game builds from its metals' own textures at load time
        # (AlloyFusionSource); the PNG alloy_art.py writes is the fallback
        write(f"assets/{NS}/models/item/{alloy.id}_ingot.json",
              {"parent": "minecraft:item/generated", "textures": {"layer0": f"{NS}:item/alloy/{alloy.id}"}})
        old = os.path.join(ROOT, f"assets/{NS}/textures/item/{alloy.id}_ingot.png")
        if os.path.exists(old):
            os.remove(old)
        lang[f"material.{NS}.{alloy.id}"] = alloy.name
        lang[f"item.{NS}.{alloy.id}_ingot"] = f"{alloy.name} Ingot"
        names = [lang.get(f"material.{NS}.{p}", p.replace("_", " ").title()) for p in alloy.parents]
        listed = ", ".join(names[:-1]) + " and " + names[-1]
        catalyst = alloy.catalyst.split(":")[1].replace("_", " ").title()
        n = len(names)
        lang[f"jei.{NS}.alloy.{alloy.id}"] = (
            f"A Crossroads alloy of {listed}. Without Productive Metalworks: craft "
            f"{' + '.join('2 ' + x for x in names)} + 1 {catalyst} into {n} ingots. With it: melt "
            f"{'both' if n == 2 else 'all ' + str(n)} in the Foundry, pull equal amounts of each into the Gear Forge "
            f"basin and Mix, then cast the molten {alloy.name} on an ingot cast.")
        listing.append({"id": alloy.id, "mods": list(alloy.mods), "catalyst": alloy.catalyst,
                        "inputs": [molten_of(ing) for ing in ings], "output": f"{NS}:molten_{alloy.id}",
                        "tint": alloy_art.tint(alloy.id)})
    from alloy_defs import GEAR_FORGE_MIXES
    mixes = []
    for mid, metals, mods, ingot in GEAR_FORGE_MIXES:
        names = [lang.get(f"material.{NS}.{m}", m.replace("_", " ").title()) for m in metals]
        lang[f"jei.{NS}.alloy.{mid}"] = (
            f"{lang.get(f'material.{NS}.{mid}', mid)} has no recipe of its own. With Productive Metalworks, melt "
            f"{' and '.join(names)} in the Foundry, pull equal amounts of each into the Gear Forge basin and Mix, then "
            f"cast it on an ingot cast.")
        mixes.append({"id": mid, "mods": list(mods), "inputs": [molten_of(load(m)["crafting"]["ingredient"]) for m in metals],
                      "output": f"{NS}:molten_{mid}", "ingot": ingot})
    alloy_art.write_all(NS)
    from alloy_palettes import FUSION_DETAILS, NON_INGOT, TEXTURES
    from alloy_defs import DRAWN, FUSION_STYLE

    def style(a):
        st = FUSION_STYLE.get(a.id, {})
        return {"base": a.parents.index(st["base"]) if "base" in st else -1,
                "colors": [a.parents.index(p) for p in st.get("colors", a.parents)],
                "max_shade": st.get("max_shade", 1.0),
                "details": [a.parents.index(p) for p in st.get("details", a.parents)],
                "rainbow_rim": [a.parents.index(p) for p in st.get("rainbow_rim", [])],
                **({"base_texture": st["base_texture"]} if "base_texture" in st else {})}

    write(f"assets/{NS}/alloy_fusion.json", {"alloys": [
        {"id": a.id, "fusion": a.id not in DRAWN, **style(a), "parents": [{"texture": TEXTURES[p], "ingot": p not in NON_INGOT, "detail": FUSION_DETAILS.get(p)}
                                 for p in a.parents]} for a in ALLOYS]})
    # in-game textures: alloy ingots fused from their metals, add-on casts cut from their blueprints (tools/casts.py)
    write(f"assets/minecraft/atlases/blocks.json", {"sources": [{"type": f"{NS}:alloy_fusion"},
                                                                {"type": f"{NS}:cast_shapes"}]})
    write(f"assets/{NS}/lang/en_us.json", lang)
    write(f"assets/{NS}/alloys.json", listing)
    # the same list compiled in, so registering the ingots never depends on reading a resource at startup
    rows = ",\n".join(
        f'            new Entry("{e["id"]}", List.of({", ".join(chr(34) + m + chr(34) for m in e["mods"])}), '
        f'List.of({", ".join(chr(34) + x + chr(34) for x in e["inputs"])}), "{e["output"]}", 0x{e["tint"]})'
        for e in listing)
    q = chr(34)
    mix_rows = ",\n".join(
        f'            new Mix("{e["id"]}", List.of({", ".join(q + m + q for m in e["mods"])}), '
        f'List.of({", ".join(q + x + q for x in e["inputs"])}), "{e["output"]}", "{e["ingot"]}")' for e in mixes)
    java = f"""package io.github.rickygamer28.silentcrossroads;

import java.util.List;

/** Generated by tools/alloys.py from tools/alloy_defs.py. Do not edit by hand. */
public final class AlloyData {{
    private AlloyData() {{}}

    /** tint: the color the vanilla iron ingot is multiplied by for this alloy's ingot (layer 0 of its model) */
    public record Entry(String id, List<String> mods, List<String> inputs, String output, int tint) {{}}

    public static final List<Entry> ALLOYS = List.of(
{rows});

    /** Other mods' alloys with no recipe of their own, which the Gear Forge mixes: ingot is the item it casts into */
    public record Mix(String id, List<String> mods, List<String> inputs, String output, String ingot) {{}}

    public static final List<Mix> MIXES = List.of(
{mix_rows});
}}
"""
    jpath = os.path.join(ROOT, "..", "java", "io", "github", "rickygamer28", "silentcrossroads", "AlloyData.java")
    with open(jpath, "w") as f:
        f.write(java)
    print(len(ALLOYS), "alloys")


if __name__ == "__main__":
    main()
