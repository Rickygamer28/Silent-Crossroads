"""Puts every Silent Crossroads metal and gem material in the Foundry.

Runs after the material generators. For each material with main stats whose category is metal or gem:
  - if nothing melts its ingredient yet, gives it a molten fluid (registered by MoltenMetalsAuto.java) with melting
    recipes for the item, its nugget, storage block, ore, raw ore and raw ore block (whichever of those common tags
    exist in the pack), and casting recipes back into the item (ingot cast for metals, gem cast for gems), the nugget
    and the block;
  - adds the "casting" category, so Silent Gear Metalworks casts its parts and the Gear Forge accepts it.
Organic, cloth, fibre and rock materials stay crafting-table materials.

Ore amounts follow Productive Metalworks' iron and diamond: ore 3 ingots / 3 gems, raw ore 2 ingots, raw ore
block 18 ingots, storage block 9.

Item ids for the casting results come from tools/foundry_items.json, which `--resolve <index.json>` writes from an
index of the pack's mod jars (tag contents), so nothing here guesses an id.

Run: python3 tools/foundry_all.py            (part of generate_all.sh)
     python3 tools/foundry_all.py --resolve /path/to/tagindex.json
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "src", "main", "resources")
JAVA = os.path.join(ROOT, "..", "java", "io", "github", "rickygamer28", "silentcrossroads", "compat", "metalworks",
                    "MoltenMetalsAuto.java")
ITEMS = os.path.join(HERE, "foundry_items.json")
NS, PMW = "silentcrossroads", "productivemetalworks"
INGOT, NUGGET, BLOCK = 90, 10, 810
GEM, GEM_BLOCK = 100, 900
SKIP_CATS = {"organic", "cloth", "fiber", "rock"}
SKIP = {"chains"}   # vanilla chains: melting them gives Productive Metalworks' molten iron
TEMP = {"basic": 800, "intermediate": 1000, "advanced": 1200, "endgame": 1500}


def amounts(kind):
    """(form, tag pattern, mB) for every form of one metal or gem. {b} is the base name."""
    if kind == "gem":
        return [("block", "c:storage_blocks/{b}", GEM_BLOCK), ("ore", "c:ores/{b}", 3 * GEM)]
    return [("nugget", "c:nuggets/{b}", NUGGET), ("block", "c:storage_blocks/{b}", BLOCK),
            ("ore", "c:ores/{b}", 3 * INGOT), ("raw", "c:raw_materials/{b}", 2 * INGOT),
            ("raw_block", "c:storage_blocks/raw_{b}", 18 * INGOT)]


def base_name(tag):
    return tag.rsplit("/", 1)[-1]


def loaded(*mods):
    return [{"type": "neoforge:mod_loaded", "modid": m} for m in dict.fromkeys(mods) if m]


def not_empty(tag):
    return {"type": "neoforge:not", "value": {"type": "neoforge:tag_empty", "tag": tag}}


def write(path, obj):
    path = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def materials():
    files = glob.glob(os.path.join(ROOT, "data", NS, "silentgear_materials", "*.json"))
    for f in sorted(files):
        d = json.load(open(f))
        if "silentgear:main" not in d.get("properties", {}):
            continue
        yield os.path.basename(f)[:-5], f, d


def kind_of(mid, d):
    cats = set(d["crafting"]["categories"])
    if mid in SKIP or cats & SKIP_CATS:
        return None
    if "gem" in cats:
        return "gem"
    if "metal" in cats:
        return "metal"
    return None


def melted_keys():
    """Ingredient keys (#tag or item) that some melting recipe here already melts, leaving out the recipes this
    script wrote itself on an earlier run (their fluids aren't in add_metals.py's MoltenMetalsData)."""
    data = open(os.path.join(os.path.dirname(JAVA), "MoltenMetalsData.java")).read()
    others = set(re.findall(r'new Spec\("([a-z0-9_]+)"', data))
    keys = set()
    for f in glob.glob(os.path.join(ROOT, "data", "*", "recipe", "melting", "*.json")):
        d = json.load(open(f))
        fluid = (d.get("result") or [{}])[0].get("id", "")
        if fluid.startswith(f"{NS}:molten_") and fluid.split("molten_", 1)[1] not in others:
            continue
        ing = d.get("ingredient", {})
        keys.add("#" + ing["tag"] if "tag" in ing else ing.get("item"))
    return keys


# ------------------------------------------------------------------------------------------- resolving item ids

def resolve(index_path):
    index = json.load(open(index_path))
    tags = {k: set(v) for k, v in index["tags"].items()}
    for f in glob.glob(os.path.join(ROOT, "data", "*", "tags", "item", "**", "*.json"), recursive=True):
        rel = os.path.relpath(f, os.path.join(ROOT, "data")).replace(os.sep, "/")
        ns, _, _, path = rel.split("/", 3)
        vals = [v if isinstance(v, str) else v.get("id") for v in json.load(open(f)).get("values", [])]
        tags.setdefault(f"{ns}:{path[:-5]}", set()).update(vals)
    items = set(index["items"])

    def expand(tag, seen=()):
        out = []
        for v in sorted(tags.get(tag, ())):
            if v.startswith("#"):
                if v[1:] not in seen:
                    out += expand(v[1:], seen + (tag,))
            elif v in items or v.startswith("minecraft:"):
                out.append(v)
        return out

    def pick(tag, prefer):
        found = expand(tag)
        found.sort(key=lambda i: (i.split(":")[0] != prefer, i.split(":")[0] == "minecraft", i))
        return found[0] if found else None

    melted = melted_keys() | set(index.get("melts", {}))
    result = {}
    for mid, _, d in materials():
        kind = kind_of(mid, d)
        if not kind:
            continue
        tag = d["crafting"]["ingredient"].get("tag")
        if not tag:
            continue
        main = pick(tag, None)
        if not main:
            print(f"  {mid}: no item for #{tag} in the jars here, skipped")
            continue
        mod = main.split(":")[0]
        b = base_name(tag)
        entry = {"kind": kind, "tag": tag, "item": main, "mod": mod, "melts": "#" + tag in melted}
        for form, pattern, _ in amounts(kind):
            t = pattern.format(b=b)
            if t in tags and form in ("nugget", "block"):
                entry[form] = pick(t, mod)
        result[mid] = entry
    with open(ITEMS, "w") as f:
        json.dump(result, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"resolved {len(result)} materials into {os.path.relpath(ITEMS)}")


# ----------------------------------------------------------------------------------------------- generating

def ore_forms(fluid, mod, temp, base, kind, have):
    """Melting recipes for the nugget, block, ore and raw forms of a molten metal, skipping forms it already has."""
    for form, pattern, amount in amounts(kind):
        if form in have:
            continue
        tag = pattern.format(b=base)
        yield form, {
            "neoforge:conditions": loaded(PMW, mod) + [not_empty(tag)],
            "type": f"{PMW}:item_melting", "ingredient": {"tag": tag},
            "maximum_temperature": 0, "minimum_temperature": temp,
            "result": [{"amount": amount, "id": fluid}]}


def main():
    resolved = json.load(open(ITEMS))
    melted = melted_keys()
    units_path = os.path.join(ROOT, f"compat/{PMW}/data/{PMW}/data_maps/fluid/unit_map.json")
    units = json.load(open(units_path))
    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    rows, added, castable = [], [], 0

    for mid, path, d in materials():
        kind = kind_of(mid, d)
        r = resolved.get(mid)
        if not kind or not r:
            continue
        tag = d["crafting"]["ingredient"].get("tag")
        if "#" + tag not in melted and not r["melts"]:
            # a molten fluid of its own
            mod, fluid, fluid_tag = r["mod"], f"{NS}:molten_{mid}", f"c:molten_{mid}"
            stage = next((c for c in d["crafting"]["categories"] if c in TEMP), "intermediate")
            temp = TEMP[stage]
            one = GEM if kind == "gem" else INGOT
            cond = loaded(PMW, mod)
            write(f"data/c/tags/fluid/molten_{mid}.json", {"replace": False, "values": [{"id": fluid, "required": False}]})
            write(f"data/{NS}/recipe/melting/{mid}_{kind}.json", {
                "neoforge:conditions": cond + [not_empty(tag)], "type": f"{PMW}:item_melting",
                "ingredient": {"tag": tag}, "maximum_temperature": 0, "minimum_temperature": temp,
                "result": [{"amount": one, "id": fluid}]})
            for form, recipe in ore_forms(fluid, mod, temp, base_name(tag), kind, set()):
                write(f"data/{NS}/recipe/melting/{mid}_{form}.json", recipe)
            write(f"data/{NS}/recipe/casting/{mid}_{kind}.json", {
                "neoforge:conditions": cond, "type": f"{PMW}:item_casting",
                "cast": {"item": f"{PMW}:{kind if kind == 'gem' else 'ingot'}_cast"}, "consume_cast": False,
                "fluid": {"amount": one, "tag": fluid_tag}, "result": {"count": 1, "id": r["item"]}})
            if r.get("nugget"):
                write(f"data/{NS}/recipe/casting/{mid}_nugget.json", {
                    "neoforge:conditions": cond, "type": f"{PMW}:item_casting", "cast": {"item": f"{PMW}:nugget_cast"},
                    "consume_cast": False, "fluid": {"amount": NUGGET, "tag": fluid_tag},
                    "result": {"count": 1, "id": r["nugget"]}})
            if r.get("block"):
                write(f"data/{NS}/recipe/casting/{mid}_block.json", {
                    "neoforge:conditions": cond, "type": f"{PMW}:block_casting", "cast": [], "consume_cast": False,
                    "fluid": {"amount": GEM_BLOCK if kind == "gem" else BLOCK, "tag": fluid_tag},
                    "result": {"count": 1, "id": r["block"]}})
            unit = [{"amount": GEM, "unit": "gem"}, {"amount": GEM_BLOCK, "unit": "block"}] if kind == "gem" else \
                [{"amount": NUGGET, "unit": "nugget"}, {"amount": INGOT, "unit": "ingot"}, {"amount": BLOCK, "unit": "block"}]
            units["values"][fluid] = {"neoforge:conditions": loaded(PMW), "units": unit}
            lang[f"fluid_type.{NS}.molten_{mid}"] = "Molten " + lang.get(f"material.{NS}.{mid}", mid.replace("_", " ").title())
            color = int(d["display"]["color"].lstrip("#"), 16)
            light = 12 if stage == "endgame" else 10 if kind == "gem" else 6
            rows.append(f'            new MoltenMetalsData.Spec("{mid}", 0x{color:08X}, {light}, {temp})')
            added.append(mid)
        if "casting" not in d["crafting"]["categories"]:
            d["crafting"]["categories"].append("casting")
            with open(path, "w") as f:
                json.dump(d, f, indent=2)
                f.write("\n")
            castable += 1

    with open(units_path, "w") as f:
        json.dump(units, f, indent=2)
        f.write("\n")
    with open(lang_path, "w") as f:
        json.dump(lang, f, indent=2)
        f.write("\n")
    with open(JAVA, "w") as f:
        f.write("package io.github.rickygamer28.silentcrossroads.compat.metalworks;\n\n"
                "import java.util.List;\n\n"
                "/** Generated by tools/foundry_all.py - edit the script, not this file. Metals and gems that got a molten\n"
                " * fluid so every Crossroads metal and gem can go in the Foundry. */\n"
                "final class MoltenMetalsAuto {\n"
                "    static final List<MoltenMetalsData.Spec> ALL = List.of(\n" + ",\n".join(rows) + "\n    );\n\n"
                "    private MoltenMetalsAuto() {}\n}\n")
    print(f"foundry: {len(added)} new molten metals and gems, {castable} materials made castable")


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--resolve":
        resolve(sys.argv[2])
    else:
        main()
