"""Read how plentiful each material's source really is, from the mods' own jars (2026-12, the test pack's versions).

    python3 tools/read_sources.py <folder of mod jars> <vanilla client jar>

writes tools/source_data.json, which metal_difficulty.py reads (the jars aren't in the repository, so the numbers are
kept). Three things, one per gap in the old score:

  ores:   how much of the material a chunk holds. Each placed ore feature that places the material's ore block counts
          veins per chunk (count, divided by a rarity filter's chance) times vein size, times what one ore block drops
          without Fortune. Vanilla's iron and diamond are measured the same way as the yardstick.
  mobs:   how many drop per kill without Looting: every pool's rolls, the entry's share of its pool, any random chance
          and the count. The best mob is kept (the one that drops most), with every mob that drops it listed.
  spawns: where that mob spawns, when a biome modifier (neoforge:add_spawns) says so: how many biomes its spawn list
          names, after resolving biome tags. Mods that set spawns in code or config have no entry.
"""
import io
import json
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "source_data.json")


def mean_number(n):
    """The mean of a loot-table number: a constant, or a uniform range of whole numbers (as the game rolls them)."""
    if isinstance(n, (int, float)):
        return float(n)
    if isinstance(n, dict):
        t = n.get("type", "minecraft:uniform")
        if t in ("minecraft:constant",):
            return mean_number(n.get("value", 0))
        if isinstance(n.get("value"), dict) and "min_inclusive" in n["value"]:   # worldgen int providers
            v = n["value"]
            if t.endswith("biased_to_bottom"):
                return (float(v["min_inclusive"]) * 2 + float(v["max_inclusive"])) / 3
            return (float(v["min_inclusive"]) + float(v["max_inclusive"])) / 2
        if "min_inclusive" in n:
            return (float(n["min_inclusive"]) + float(n["max_inclusive"])) / 2
        if t.endswith("weighted_list"):
            dist = n.get("distribution", [])
            tw = sum(x.get("weight", 1) for x in dist) or 1
            return sum(mean_number(x.get("data", 0)) * x.get("weight", 1) for x in dist) / tw
        if t.endswith("clamped"):
            return mean_number(n.get("value", n.get("source", 1)))
        if "min" in n and "max" in n:
            lo, hi = int(mean_number(n["min"]) // 1), int(mean_number(n["max"]) // 1)
            vals = [max(0, v) for v in range(lo, hi + 1)] or [0]
            return sum(vals) / len(vals)
        if t == "minecraft:binomial":
            return mean_number(n.get("n", 0)) * mean_number(n.get("p", 0))
        return 1.0
    try:
        return float(n)
    except (TypeError, ValueError):
        return 1.0


def chance_of(conditions):
    c = 1.0
    for cond in conditions or []:
        kind = cond.get("condition", "")
        if kind == "minecraft:random_chance":
            ch = cond.get("chance", 1.0)
            c *= ch if isinstance(ch, (int, float)) else mean_number(ch)
        elif kind in ("minecraft:random_chance_with_looting", "minecraft:random_chance_with_enchanted_bonus"):
            ch = cond.get("unenchanted_chance", cond.get("chance", 1.0))
            c *= ch if isinstance(ch, (int, float)) else mean_number(ch)
        elif kind == "minecraft:killed_by_player":
            pass
        elif kind in ("minecraft:entity_properties", "minecraft:damage_source_properties"):
            pass  # on fire, a frog, a charged creeper...: counted as if it holds (noted by hand where it matters)
    return c


def expected_drops(table, item):
    """How many of item one roll of the table gives, on average, without Looting or Fortune."""
    total = 0.0
    for pool in table.get("pools", []):
        rolls = mean_number(pool.get("rolls", 1)) + 0 * mean_number(pool.get("bonus_rolls", 0))
        pchance = chance_of(pool.get("conditions"))
        entries = pool.get("entries", [])
        weights = sum(e.get("weight", 1) for e in entries if e.get("type", "minecraft:item") != "minecraft:empty") \
            + sum(e.get("weight", 1) for e in entries if e.get("type") == "minecraft:empty")
        for e in entries:
            for leaf, w in _leaves(e):
                if leaf.get("name") != item:
                    continue
                count = 1.0
                for f in leaf.get("functions", []):
                    if f.get("function") == "minecraft:set_count" and not f.get("add"):
                        count = mean_number(f.get("count", 1))
                share = w / weights if weights else 1.0
                total += rolls * pchance * share * chance_of(leaf.get("conditions")) * count
    return total


def _leaves(entry, weight=None):
    w = entry.get("weight", 1) if weight is None else weight
    t = entry.get("type", "minecraft:item")
    if t in ("minecraft:alternatives", "minecraft:group", "minecraft:sequence"):
        kids = entry.get("children", [])
        if t == "minecraft:alternatives":
            kids = kids[-1:]  # the plain (no silk touch, no shears) branch comes last
        for k in kids:
            yield from _leaves(k, w)
    elif t == "minecraft:item":
        yield entry, w


def _anchor_y(a, default):
    if not isinstance(a, dict):
        return default
    if "absolute" in a:
        return a["absolute"]
    if "above_bottom" in a:
        return -64 + a["above_bottom"]
    if "below_top" in a:
        return 320 - a["below_top"]
    return default


def solid_share(h):
    """The share of a height range's veins between y -64 and 96, where the Overworld is mostly solid (uniform or
    trapezoid): a vein placed in the open air above that places nothing."""
    t = h.get("type", "minecraft:uniform")
    lo = _anchor_y(h.get("min_inclusive"), -64)
    hi = _anchor_y(h.get("max_inclusive"), 320)
    if hi <= lo:
        return 1.0
    steps = 400
    tot = inside = 0.0
    plateau = h.get("plateau", 0)
    for i in range(steps):
        y = lo + (hi - lo) * (i + 0.5) / steps
        if t.endswith("trapezoid"):
            mid, half = (lo + hi) / 2, (hi - lo) / 2
            w = 1.0 if abs(y - mid) <= plateau / 2 else max(0.0, 1 - (abs(y - mid) - plateau / 2) / max(1e-9, half - plateau / 2))
        else:
            w = 1.0
        tot += w
        if -64 <= y <= 96:
            inside += w
    return inside / tot if tot else 1.0


def read_jars(folder, vanilla):
    files = {}
    jars = [os.path.join(folder, f) for f in sorted(os.listdir(folder)) if f.endswith(".jar")] + [vanilla]
    for jar in jars:
        try:
            z = zipfile.ZipFile(jar)
        except zipfile.BadZipFile:
            continue
        for name in z.namelist():
            if not name.startswith("data/") or not name.endswith(".json"):
                continue
            if not re.search(r"/(loot_table|loot_tables|worldgen|biome_modifier|neoforge/biome_modifier|tags/worldgen/biome|"
                             r"forge/biome_modifier|recipe|recipes)/", name):
                continue
            try:
                files[name] = json.loads(z.read(name))
            except Exception:
                pass
    return files


def rid(path, kind):
    """data/<ns>/<kind>/<path>.json -> ns:path"""
    m = re.match(r"data/([^/]+)/" + kind + r"/(.+)\.json$", path)
    return f"{m.group(1)}:{m.group(2)}" if m else None


def main(folder, vanilla):
    files = read_jars(folder, vanilla)
    loot = {}
    for p, d in files.items():
        for kind in ("loot_table", "loot_tables"):
            r = rid(p, kind)
            if r:
                loot[r] = d
    configured = {rid(p, "worldgen/configured_feature"): d for p, d in files.items() if "/worldgen/configured_feature/" in p}
    placed = {rid(p, "worldgen/placed_feature"): d for p, d in files.items() if "/worldgen/placed_feature/" in p}
    biome_tags = {rid(p, "tags/worldgen/biome"): d for p, d in files.items() if "/tags/worldgen/biome/" in p}
    modifiers = [d for p, d in files.items() if "biome_modifier/" in p]
    used = set()
    for m in modifiers:
        f = m.get("features")
        used.update([f] if isinstance(f, str) else f or [])
    for p, d in files.items():  # vanilla biomes list their features
        if "/worldgen/biome/" in p:
            for step in d.get("features", []):
                used.update(step)

    # every placed ore feature: veins per chunk, vein size, the share of its veins that land in solid ground (the
    # Overworld's stone and deepslate, y -64 to 64; a vein placed in the air of a mountain range places nothing), and
    # the ore blocks it places
    features = {}
    for pid, pf in placed.items():
        feat = pf.get("feature")
        cf = configured.get(feat) if isinstance(feat, str) else feat
        if not isinstance(cf, dict) or "config" not in cf or cf["config"].get("size") is None:
            continue
        cfg = cf["config"]
        veins, solid = 1.0, 1.0
        for step in pf.get("placement", []):
            t = step.get("type")
            if t == "minecraft:count":
                veins *= mean_number(step.get("count", 1))
            elif t == "minecraft:rarity_filter":
                veins /= max(1, step.get("chance", 1))
            elif t == "minecraft:height_range":
                solid = solid_share(step.get("height", {}))
        blocks = sorted({t["state"]["Name"] for t in cfg.get("targets", []) if isinstance(t.get("state"), dict)})
        if blocks:
            features[pid] = {"veins": round(veins, 4), "size": cfg["size"], "solid": round(solid, 3),
                             "discard": cfg.get("discard_chance_on_air_exposure", 0.0),
                             "blocks": blocks, "used": pid in used}

    def block_items(block):
        ns, path = block.split(":")
        t = loot.get(f"{ns}:blocks/{path}")
        out = {}
        if t:
            for pool in t.get("pools", []):
                for e in pool.get("entries", []):
                    for leaf, _ in _leaves(e):
                        if leaf.get("name"):
                            out[leaf["name"]] = round(expected_drops(t, leaf["name"]), 3)
        return out
    ore_blocks = sorted({b for f in features.values() for b in f["blocks"]})
    block_drops = {b: block_items(b) for b in ore_blocks}

    # item -> mobs that drop it
    drops = {}
    for lid, t in loot.items():
        if ":entities/" not in lid and ":entity/" not in lid:
            continue
        mob = lid.replace(":entities/", ":").replace(":entity/", ":")
        names = set()
        for pool in t.get("pools", []):
            for e in pool.get("entries", []):
                for leaf, _ in _leaves(e):
                    if leaf.get("name"):
                        names.add(leaf["name"])
        for n in names:
            x = expected_drops(t, n)
            if x > 0:
                drops.setdefault(n, []).append({"mob": mob, "per_kill": round(x, 4)})

    # mob -> how many biomes it spawns in (from biome modifiers)
    def resolve(tag, seen=()):
        vals = biome_tags.get(tag.lstrip("#"), {}).get("values", [])
        out = set()
        for v in vals:
            v = v if isinstance(v, str) else v.get("id", "")
            if v.startswith("#"):
                if v not in seen:
                    out |= resolve(v, seen + (v,))
            else:
                out.add(v)
        return out
    spawns = {}
    for m in modifiers:
        if m.get("type") not in ("neoforge:add_spawns", "forge:add_spawns"):
            continue
        b = m.get("biomes")
        biomes = set()
        for x in ([b] if isinstance(b, str) else b or []):
            biomes |= resolve(x) if x.startswith("#") else {x}
        sp = m.get("spawners") or m.get("spawner")
        for s in ([sp] if isinstance(sp, dict) else sp or []):
            spawns.setdefault(s.get("type"), set()).update(biomes)
    # what one item turns into, for recipes made of one kind of item (8 fragments -> 1 ingot, raw ore -> ingot)
    conversions = {}
    for p, d in files.items():
        if not re.search(r"^data/[^/]+/recipes?/", p) or not isinstance(d, dict):
            continue
        res = d.get("result")
        if isinstance(res, str):
            out_id, out_n = res, 1
        elif isinstance(res, dict):
            out_id, out_n = res.get("id") or res.get("item"), res.get("count", 1)
        else:
            continue
        t = d.get("type", "")
        ings = []
        if t.endswith(("smelting", "blasting")):
            ing = d.get("ingredient")
            ings = [ing] if ing else []
        elif t.endswith("crafting_shapeless"):
            ings = d.get("ingredients", [])
        elif t.endswith("crafting_shaped"):
            key = d.get("key", {})
            for row in d.get("pattern", []):
                for ch in row:
                    if ch in key:
                        ings.append(key[ch])
        else:
            continue
        items = set()
        for ing in ings:
            if isinstance(ing, list):
                ing = ing[0] if ing else {}
            if isinstance(ing, str):
                items.add(ing)
            elif isinstance(ing, dict) and ing.get("item"):
                items.add(ing["item"])
            else:
                items.add(None)
        if len(items) == 1 and None not in items and ings:
            conversions.setdefault(out_id, []).append({"from": items.pop(), "n": len(ings), "out": out_n,
                                                       "type": t.split(":")[-1]})
    dropped = {i for b in block_drops.values() for i in b} | set(drops)
    conversions = {k: [c for c in v if c["from"] in dropped] for k, v in conversions.items()}
    conversions = {k: v for k, v in conversions.items() if v}
    data = {"conversions": conversions, "ore_features": features, "block_drops": block_drops, "drops": drops, "spawns": {k: sorted(v) for k, v in spawns.items()}}
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"{len(features)} ore features, {len(ore_blocks)} ore blocks, {len(drops)} mob-dropped items, {len(spawns)} mobs with spawn lists -> {OUT}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
