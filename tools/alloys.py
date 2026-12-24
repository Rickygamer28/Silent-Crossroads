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
    from alloy_defs import material_file
    return json.load(open(material_file(mid, ROOT)))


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
        # an alloy always beats its best metal by at least half its usual step, even where a cap would hold it
        floor = max(values) * (1 + (bonus - 1) / 2)
        if key in caps:
            best = min(best, max(floor, caps[key] * BAND_SLACK))
        cap = num(top.get(key))
        if cap and alloy.id not in ENDGAME:
            # held just under the top Allthemodium alloy, except that an alloy of a metal past that (neutronium,
            # crystal matrix, cursium, mithminite...) still beats that metal by half a step
            best = min(best, max(cap * 0.97, floor))
        rounded = float(round(best)) if key in ("durability", "armor", "armor_durability", "magic_armor") \
            else round(best * 2) / 2
        main[key] = max(rounded, float(max(values)))  # rounding never takes it below its best metal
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


PMW = "productivemetalworks"
INGOT, BLOCK = 90, 810


def write_block(alloy, mod_conditions, lang):
    """A storage block for the alloy: 9 ingots, back to 9 ingots, melts to 810 mB and casts in the casting basin."""
    bid, ingot = f"{alloy.id}_block", f"{NS}:{alloy.id}_ingot"
    block = f"{NS}:{bid}"
    write(f"data/c/tags/item/storage_blocks/{alloy.id}.json", {"replace": False, "values": [{"id": block, "required": False}]})
    write(f"data/c/tags/block/storage_blocks/{alloy.id}.json", {"replace": False, "values": [{"id": block, "required": False}]})
    write(f"data/{NS}/recipe/alloy_block/{bid}.json", {
        "neoforge:conditions": mod_conditions, "type": "minecraft:crafting_shaped", "category": "misc",
        "pattern": ["###", "###", "###"], "key": {"#": {"tag": f"c:ingots/{alloy.id}"}},
        "result": {"id": block, "count": 1}})
    write(f"data/{NS}/recipe/alloy_block/{alloy.id}_ingot_from_block.json", {
        "neoforge:conditions": mod_conditions, "type": "minecraft:crafting_shapeless", "category": "misc",
        "ingredients": [{"tag": f"c:storage_blocks/{alloy.id}"}], "result": {"id": ingot, "count": 9}})
    write(f"data/{NS}/loot_table/blocks/{bid}.json", {
        "neoforge:conditions": mod_conditions, "type": "minecraft:block", "random_sequence": f"{NS}:blocks/{bid}",
        "pools": [{"rolls": 1, "entries": [{"type": "minecraft:item", "name": block}],
                   "conditions": [{"condition": "minecraft:survives_explosion"}]}]})
    write(f"assets/{NS}/blockstates/{bid}.json", {"variants": {"": {"model": f"{NS}:block/{bid}"}}})
    write(f"assets/{NS}/models/block/{bid}.json",
          {"parent": "minecraft:block/cube_all", "textures": {"all": f"{NS}:block/alloy/{alloy.id}"}})
    write(f"assets/{NS}/models/item/{bid}.json", {"parent": f"{NS}:block/{bid}"})
    lang[f"block.{NS}.{bid}"] = f"Block of {alloy.name}"
    # Foundry: the block melts into 810 mB (9 ingots) at the ingot's temperature, and molten alloy casts into it in
    # the casting basin (no cast needed)
    melt = os.path.join(ROOT, f"data/{NS}/recipe/melting/{alloy.id}_ingot.json")
    temp = json.load(open(melt))["minimum_temperature"] if os.path.exists(melt) else 1000
    cond = [{"type": "neoforge:mod_loaded", "modid": PMW}] + mod_conditions
    write(f"data/{NS}/recipe/melting/{bid}.json", {
        "neoforge:conditions": cond, "type": f"{PMW}:item_melting", "ingredient": {"tag": f"c:storage_blocks/{alloy.id}"},
        "maximum_temperature": 0, "minimum_temperature": temp,
        "result": [{"amount": BLOCK, "id": f"{NS}:molten_{alloy.id}"}]})
    write(f"data/{NS}/recipe/casting/{bid}.json", {
        "neoforge:conditions": cond, "type": f"{PMW}:block_casting", "cast": [], "consume_cast": False,
        "fluid": {"amount": BLOCK, "tag": f"c:molten_{alloy.id}"}, "result": {"count": 1, "id": block}})


def block_tags():
    """Pickaxe, iron tool, beacon base: the same as vanilla's metal blocks."""
    blocks = [{"id": f"{NS}:{a.id}_block", "required": False} for a in ALLOYS]
    # the Gear Forge's bricks need a pickaxe to drop too (any pickaxe, like nether bricks); they exist with Metalworks
    forge = [{"id": f"{NS}:{b}", "required": False} for b in ("gear_forge_bricks", "gear_forge_link", "gear_forge_controller")]
    for tag in ("minecraft/tags/block/mineable/pickaxe", "minecraft/tags/block/needs_iron_tool",
                "minecraft/tags/block/beacon_base_blocks", f"{NS}/tags/block/alloy_blocks"):
        write(f"data/{tag}.json", {"replace": False, "values": blocks + (forge if tag.endswith("mineable/pickaxe") else [])})
    write(f"data/{NS}/tags/item/alloy_blocks.json", {"replace": False, "values": blocks})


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
                        "tint": alloy_art.tint(alloy.id), "colors": list(alloy.colors)})
        write_block(alloy, conditions[:-1], lang)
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
    block_tags()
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
    # in-game textures: alloy ingots fused from their metals, add-on casts cut from their blueprints (tools/casts.py),
    # and the gear shading's band sprites cut from Silent Gear's part textures (client/shading/GearBandSource)
    write("assets/minecraft/atlases/blocks.json", {"sources": [{"type": f"{NS}:alloy_fusion"},
                                                               {"type": f"{NS}:cast_shapes"},
                                                               {"type": f"{NS}:gear_bands"}]})
    write(f"assets/{NS}/lang/en_us.json", lang)
    write(f"assets/{NS}/alloys.json", listing)
    # the same list compiled in, so registering the ingots never depends on reading a resource at startup
    rows = ",\n".join(
        f'            new Entry("{e["id"]}", List.of({", ".join(chr(34) + m + chr(34) for m in e["mods"])}), '
        f'List.of({", ".join(chr(34) + x + chr(34) for x in e["inputs"])}), "{e["output"]}", 0x{e["tint"]}, '
        f'List.of({", ".join("0x" + c.upper() for c in e["colors"])}))'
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

    /**
     * tint: the color the vanilla iron ingot is multiplied by for this alloy's ingot (layer 0 of its model);
     * colors: one 0xRRGGBB per metal, in order, that the alloy's look (ingot, block, worn armor) flows through
     */
    public record Entry(String id, List<String> mods, List<String> inputs, String output, int tint, List<Integer> colors) {{}}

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


PROFILE_LEAN = 0.05


def difficulty_stats(alloy, parents, cur, ctx, formula):
    """Head stats from the alloy's difficulty, the way balance.py sets a metal's: the percentile its difficulty picks
    among all metals (a little lower for strong traits), each stat keeping the alloy's own profile. Then at least its
    best metal plus its usual step (half of it where the cap holds it), never below its stats before balancing (unless a metal of it meets its own
    target half way), and held just under the strongest metal unless it is one of the endgame alloys."""
    import balance
    import metal_difficulty as md
    d = md.alloy_difficulty(alloy)
    main = cur["properties"]["silentgear:main"]
    tv = md.trait_value(main.get("traits", []))
    pct = 0.10 + 0.20 * (d - 1) - max(-0.08, min(0.08, 0.01 * (tv - ctx["median_traits"])))
    before = ctx["base"].get(alloy.id, {})
    mains = [p["properties"].get("silentgear:main", {}) for p in parents]
    stats = [st for st in balance.FLOOR_STATS if num(main.get(st)) is not None]
    ranks = {st: balance.rank(ctx["population"][st], before.get(st, 0.0)) for st in stats}
    mean_rank = sum(ranks.values()) / len(ranks) if ranks else 0.5
    # never below its stats before balancing, whatever its metals: an alloy that players already had never gets weaker
    keep_before = True
    bonus = BONUS[len(parents)]
    out = {}  # formula: the stats alloy_material gives (its best metal plus the usual step)
    for st in stats:
        values = [v for v in (num(m.get(st)) for m in mains) if v is not None]
        best = max(values) if values else 0.0
        # its own profile moves a stat at most 5 points from its difficulty's percentile: a metal far off our scale (Silent
        # Gear's own Refined Obsidian) would otherwise push its strong stats to the very top
        lean = max(-PROFILE_LEAN, min(PROFILE_LEAN, 0.5 * (ranks[st] - mean_rank)))
        target = balance.tidy(st, balance.smooth_quantile(ctx["population"][st], pct + lean))
        # and at least its tier's target for an alloy (balance.TIERS): above the middle of the metals of its tier
        target = max(target, balance.tier_target(ctx["pairs"], st, d, balance.ALLOY_PREMIUM))
        floor = balance.tidy(st, best * (1 + (bonus - 1) / 2))  # half its step, where the cap holds it
        new = max(target, before.get(st, 0.0) if keep_before else 0.0)
        cap = num(ctx["top"].get(st))
        if cap and alloy.id not in ENDGAME:
            new = min(new, max(balance.tidy(st, cap * 0.97), floor))
            # but never below its stats before balancing (some already sat at the top alloy's)
            new = max(new, before.get(st, 0.0))
        # never below the usual alloy step over its best metal (alloy_material, with its own rounding and caps)
        out[st] = float(max(new, num(formula.get(st)) or 0.0, best))
    return d, pct, out


def restat_context():
    import balance
    import metal_difficulty as md
    base = json.load(open(balance.BASELINE))
    metals = balance.head_metals()

    def before(mid, st):
        main = metals[mid][1]["properties"]["silentgear:main"]
        return base[mid].get(st, 0.0) if mid in base else main.get(st, 0)
    # the same frozen population as balance.py (balance_population.json)
    population = {st: [before(m, st) for m in metals if balance.in_population(m) and isinstance(before(m, st), (int, float))]
                  for st in balance.FLOOR_STATS}
    values = [md.trait_value(metals[m][1]["properties"]["silentgear:main"].get("traits", [])) for m in metals
              if m in md.METALS and balance.in_population(m)]
    balance.MIDDLE.clear()
    balance.MIDDLE.update(balance.middle_set(md, base, population))
    part_base = json.load(open(balance.PART_BASELINE))
    part_pop = {(part, st): [part_base[m][part][st] for m in part_base if balance.in_population(m) and st in part_base[m].get(part, {})]
                for part, sts in balance.PART_STATS.items() for st in sts}
    return {"base": base, "population": population, "median_traits": balance.quantile(values, 0.5),
            "top": load(TOP)["properties"]["silentgear:main"], "part_pop": part_pop,
            "pairs": balance.tier_pairs(md, base, [m for m in metals if balance.in_population(m)])}


def restat():
    """After balance.py has raised the metals and gems: score each alloy (metal_difficulty.alloy_difficulty) and set
    its head stats from that difficulty like a metal's (difficulty_stats), never weaker than the best of its own metals.
    Only the stats change; the rest of the file (traits, parts, looks) stays as the later steps left it."""
    import balance
    keys = set(SCALED) | {"enchantment_value", "rarity", "armor/helmet", "armor/chestplate", "armor/leggings",
                          "armor/boots"}
    ctx = restat_context()
    changed, scores = [], {}
    for alloy in ALLOYS:
        mat, _parents = alloy_material(alloy)
        path = os.path.join(MATS, f"{alloy.id}.json")
        cur = json.load(open(path))
        new_main, main = mat["properties"]["silentgear:main"], cur["properties"]["silentgear:main"]
        d, pct, stats = difficulty_stats(alloy, _parents, cur, ctx, new_main)
        new_main.update({k: v for k, v in stats.items() if k in new_main})
        scores[alloy.id] = {"difficulty": d, "target": round(pct, 3)}
        # the pieces keep the alloy's own split of its armor, scaled to the new total, so no piece loses armor
        pieces = [k for k in ("armor/helmet", "armor/chestplate", "armor/leggings", "armor/boots") if k in main]
        if pieces and main.get("armor") and new_main.get("armor"):
            total = sum(main[k] for k in pieces) or 1
            scaled = {k: main[k] * new_main["armor"] / total for k in pieces}
            rising = new_main["armor"] >= total
            # when the total rises no piece loses armor; when it falls (an alloy of a MIDDLE metal) they all scale down
            split = {k: (max(main[k], float(int(v))) if rising else float(int(v))) for k, v in scaled.items()}
            left = int(round(new_main["armor"] - sum(split.values())))
            for k in sorted(pieces, key=lambda k: -(scaled[k] % 1))[:max(0, left)]:
                split[k] += 1
            new_main.update(split)
        diff = {k: (main.get(k), new_main[k]) for k in keys if k in new_main and main.get(k) != new_main[k]}
        main.update({k: v[1] for k, v in diff.items()})
        # tips, coatings and rods: at least the best of its metals', and lifted by its difficulty like a metal's
        # (tip durability, attack and speed and coating toughness to the same percentile; rods +20%, up to +32%)
        for part in ("silentgear:tip", "silentgear:coating", "silentgear:rod"):
            props = cur["properties"].get(part, {})
            for stat, mod in props.items():
                if not isinstance(mod, dict) or not isinstance(mod.get("value"), (int, float)):
                    continue
                best = [p["properties"].get(part, {}).get(stat, {}) for p in _parents]
                best = [b["value"] for b in best if isinstance(b, dict) and b.get("operation") == mod.get("operation")
                        and isinstance(b.get("value"), (int, float))]
                want = max(best) if best else mod["value"]
                if (part, stat) in ctx["part_pop"]:
                    t = balance.smooth_quantile(ctx["part_pop"][(part, stat)], pct)
                    want = max(want, round(t) if stat == "durability" else round(t, 1))
                elif part == "silentgear:rod" and stat == "durability" and mod.get("operation") == "MULTIPLY_TOTAL":
                    want = max(want, round(0.2 + 0.04 * max(0.0, d - 2), 2))
                if want > mod["value"]:
                    diff[part.split(":")[1] + " " + stat] = (mod["value"], want)
                    mod["value"] = float(want)
        if diff:
            with open(path, "w") as f:
                json.dump(cur, f, indent=2, sort_keys=True)
                f.write("\n")
            changed.append((alloy.id, diff))
    with open(os.path.join(os.path.dirname(__file__), "alloy_difficulty.json"), "w") as f:
        json.dump(scores, f, indent=1, sort_keys=True)
        f.write("\n")
    for aid, diff in changed:
        print("restat %s (difficulty %g): %s" % (aid, scores[aid]["difficulty"], ", ".join("%s %g -> %g" % (k, a or 0, b) for k, (a, b) in sorted(diff.items()))))
    print(f"{len(changed)} alloys restated from their difficulty and their balanced metals")


if __name__ == "__main__":
    restat() if "--restat" in sys.argv else main()
