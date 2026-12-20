"""Clamps a few part stats that ported materials had far outside every other material's range, and lifts metals whose
head stats fall well short of the other metals at their stage (stage_floors).

Run last (see generate_all.sh): python3 tools/balance.py --report
"""
import glob
import json
import os

HERE = os.path.dirname(__file__)
MATS = os.path.join(HERE, "..", "src", "main", "resources", "data", "silentcrossroads", "silentgear_materials")

# Part stat limits: a few ported materials had values far outside every other material's (a coating that tripled
# armor durability or doubled attack damage). (part, stat, operation) -> (lowest, highest).
PART_LIMITS = {
    ("silentgear:coating", "armor_durability", "MULTIPLY_TOTAL"): (0.0, 0.7),
    ("silentgear:coating", "durability", "MULTIPLY_TOTAL"): (0.0, 0.7),
    ("silentgear:coating", "attack_damage", "MULTIPLY_TOTAL"): (0.0, 0.6),
    ("silentgear:coating", "magic_damage", "MULTIPLY_TOTAL"): (0.0, 0.6),
    ("silentgear:coating", "knockback_resistance", "ADD"): (0.0, 2.0),
    ("silentgear:coating", "rarity", "ADD"): (0.0, 40.0),
    ("silentgear:lining", "armor_durability", "ADD"): (0.0, 20.0),
    ("silentgear:grip", "durability", "ADD"): (-150.0, 100.0),
}


def limit_parts():
    changed = []
    for f in sorted(glob.glob(os.path.join(MATS, "*.json"))):
        mat = json.load(open(f))
        dirty = False
        for part, stats in mat["properties"].items():
            for stat, mod in stats.items():
                if not isinstance(mod, dict) or "value" not in mod:
                    continue
                lim = PART_LIMITS.get((part, stat, mod.get("operation")))
                if lim and not lim[0] <= mod["value"] <= lim[1]:
                    new = max(lim[0], min(lim[1], mod["value"]))
                    changed.append((os.path.basename(f)[:-5], part.split(":")[1], stat, mod["value"], new))
                    mod["value"] = float(new)
                    dirty = True
        if dirty:
            with open(f, "w") as out:
                json.dump(mat, out, indent=2, sort_keys=True)
                out.write("\n")
    return changed


# ---------------------------------------------------------------- effort and reward
# How strong a mod metal's head should be follows how hard it is to get (tools/metal_difficulty.py: source, ore
# rarity, boss tier, recipe depth), how much its traits already give, and what it's good at:
#   target percentile = 0.10 + 0.20 x (difficulty - 1)        (1: 10th percentile of all metals ... 5: 90th)
#                       - 0.01 x (trait value - median), within +-0.08   (strong traits need less from stats)
#   per stat: + half the gap between that stat's percentile and the metal's average one (keeps its profile:
#             its best stats stay above its weakest)
# Each head stat below its target value (that percentile among all metals, alloys included) is raised to it; no stat
# is lowered. Everything is worked out from the stats before balancing (tools/metal_baseline.json), so running this
# again gives the same result. After changing a material's own stats, run with --rebaseline.
STAGES = ("basic", "intermediate", "advanced", "endgame")
FLOOR_STATS = ("durability", "armor_durability", "attack_damage", "magic_damage", "harvest_speed", "armor",
               "armor_toughness", "magic_armor", "ranged_damage")
ARMOR_STATS = ("armor_durability", "armor", "armor_toughness", "magic_armor")
BASELINE = os.path.join(HERE, "metal_baseline.json")


def quantile(values, q):
    """The value at that rank (no interpolation)."""
    values = sorted(values)
    return values[int((len(values) - 1) * max(0.0, min(1.0, q)))] if values else 0.0


def rank(values, v):
    """Where v sits among values, 0..1."""
    if not values:
        return 0.5
    below = sum(1 for x in values if x < v)
    equal = sum(1 for x in values if x == v)
    return (below + 0.5 * equal) / len(values)


def head_metals(category="metal"):
    out = {}
    for f in sorted(glob.glob(os.path.join(MATS, "*.json"))):
        mat = json.load(open(f))
        cats = mat.get("crafting", {}).get("categories", [])
        main = mat.get("properties", {}).get("silentgear:main", {})
        if category in cats and (category == "metal" or "metal" not in cats) and isinstance(main.get("durability"), (int, float)) and main["durability"] > 0:
            out[os.path.basename(f)[:-5]] = (f, mat)
    return out


def difficulty_targets(rebaseline=False):
    import sys
    sys.path.insert(0, HERE)
    import metal_difficulty as md
    metals = head_metals()
    gems = {k: v for k, v in head_metals("gem").items() if k in md.GEMS}
    cloth = {k: v for k, v in head_metals("cloth").items() if k in md.CLOTH}
    every = {**metals, **gems, **cloth}
    base = {} if rebaseline or not os.path.exists(BASELINE) else json.load(open(BASELINE))
    # the alloys are in the population too, at their stats before alloys.py --restat raises them with their metals,
    # so the restat never moves a metal's target
    from alloy_defs import ALLOYS
    for mid in list(md.METALS) + list(md.GEMS) + list(md.CLOTH) + [a.id for a in ALLOYS]:
        if mid in every and mid not in base:
            main = every[mid][1]["properties"]["silentgear:main"]
            base[mid] = {k: v for k, v in main.items() if isinstance(v, (int, float)) and (k in FLOOR_STATS or k.startswith("armor/"))}
    with open(BASELINE, "w") as out:
        json.dump(base, out, indent=1, sort_keys=True)
        out.write("\n")

    def before(mid, stat):
        main = every[mid][1]["properties"]["silentgear:main"]
        # a stat the material didn't have before balancing counts as 0 (balancing or the alloy restat may add it)
        return base[mid].get(stat, 0.0) if mid in base else main.get(stat, 0)
    population = {s: [before(mid, s) for mid in metals if isinstance(before(mid, s), (int, float))] for s in FLOOR_STATS}
    values = {mid: md.trait_value(m["properties"]["silentgear:main"].get("traits", [])) for mid, (_, m) in every.items()
              if mid in md.METALS or mid in md.GEMS or mid in md.CLOTH}
    # gems are measured against the metals: the same population and the same middle trait value
    median_traits = quantile([v for k, v in values.items() if k in md.METALS], 0.5)
    changed = []
    for mid, (f, mat) in every.items():
        d = md.difficulty(mid)
        if d is None:
            continue  # alloys: their stats come from their metals
        main = mat["properties"]["silentgear:main"]
        pct = 0.10 + 0.20 * (d - 1) - max(-0.08, min(0.08, 0.01 * (values[mid] - median_traits)))
        stats = ARMOR_STATS if mid in md.CLOTH else FLOOR_STATS  # cloth only makes armor
        ranks = {s: rank(population[s], before(mid, s)) for s in stats if isinstance(before(mid, s), (int, float))}
        mean_rank = sum(ranks.values()) / len(ranks) if ranks else 0.5
        lifted, dirty = [], False
        for s, r in ranks.items():
            old = before(mid, s)
            target = quantile(population[s], pct + 0.5 * (r - mean_rank))
            new = round(max(old, target), 1) if s != "durability" and s != "armor_durability" else round(max(old, target))
            if main.get(s) != new:
                main[s] = float(new)
                dirty = True
            if new > old:
                lifted.append((s, old, new))
        # per-slot armor follows the total
        # (scaled from the pieces' own total, so they add up to the armor value even where they didn't before)
        pieces = {s: base.get(mid, {}).get(f"armor/{s}") for s in ("helmet", "chestplate", "leggings", "boots")}
        pieces_total = sum(v for v in pieces.values() if v) or 0
        if "armor" in ranks and pieces_total:
            for slot, was in pieces.items():
                key = f"armor/{slot}"
                if was is not None:
                    v = round(was * main["armor"] / pieces_total, 1)
                    if main.get(key) != v:
                        main[key] = v
                        dirty = True
        if dirty:
            with open(f, "w") as out:
                json.dump(mat, out, indent=2, sort_keys=True)
                out.write("\n")
        if lifted:
            changed.append((mid, round(d, 2), round(values[mid], 1), round(pct, 2), lifted))
    return changed


# ---------------------------------------------------------------- the other parts
# Tips and coatings get the same treatment as heads: each listed metal or gem's tip (durability, attack, mining speed)
# and coating toughness are raised to the same percentile its difficulty picks for its head, measured among every
# metal's and gem's tip or coating (alloys included). Rods (+20% durability for every metal) grow with difficulty past
# 2: +4% a step, so a difficulty 5 metal's rod gives +32%. Nothing is lowered, and everything is worked out from the
# parts before balancing (tools/part_baseline.json), so running this again changes nothing.
PART_BASELINE = os.path.join(HERE, "part_baseline.json")
PART_STATS = {"silentgear:tip": ("durability", "attack_damage", "harvest_speed"), "silentgear:coating": ("armor_toughness",)}


def part_targets(rebaseline=False):
    import sys
    sys.path.insert(0, HERE)
    import metal_difficulty as md
    from alloy_defs import ALLOYS
    mats = {**head_metals(), **head_metals("gem")}
    base = {} if rebaseline or not os.path.exists(PART_BASELINE) else json.load(open(PART_BASELINE))
    for mid, (_f, mat) in mats.items():
        if mid in base:
            continue
        entry = {}
        for part in list(PART_STATS) + ["silentgear:rod"]:
            props = mat["properties"].get(part, {})
            vals = {k: v["value"] for k, v in props.items() if isinstance(v, dict) and isinstance(v.get("value"), (int, float))}
            if vals:
                entry[part] = vals
        base[mid] = entry
    with open(PART_BASELINE, "w") as out:
        json.dump(base, out, indent=1, sort_keys=True)
        out.write("\n")
    population = {(part, s): [base[m][part][s] for m in base if s in base[m].get(part, {})]
                  for part, stats in PART_STATS.items() for s in stats}
    values = {mid: md.trait_value(m["properties"]["silentgear:main"].get("traits", [])) for mid, (_, m) in mats.items()
              if mid in md.METALS or mid in md.GEMS}
    median_traits = quantile([v for k, v in values.items() if k in md.METALS], 0.5)
    changed = []
    for mid, (f, mat) in mats.items():
        d = md.difficulty(mid)
        if d is None or mid in {a.id for a in ALLOYS}:
            continue
        pct = 0.10 + 0.20 * (d - 1) - max(-0.08, min(0.08, 0.01 * (values[mid] - median_traits)))
        lifted, dirty = [], False
        for part, stats in PART_STATS.items():
            props = mat["properties"].get(part)
            if not props:
                continue
            for st in stats:
                old = base.get(mid, {}).get(part, {}).get(st)
                if old is None or st not in props:
                    continue
                target = quantile(population[(part, st)], pct)
                new = round(max(old, target)) if st == "durability" else round(max(old, target), 1)
                if props[st]["value"] != float(new):
                    props[st]["value"] = float(new)
                    dirty = True
                if new > old:
                    lifted.append((part.split(":")[1] + " " + st, old, new))
        rod = mat["properties"].get("silentgear:rod", {}).get("durability")
        old = base.get(mid, {}).get("silentgear:rod", {}).get("durability")
        if rod and old is not None and rod.get("operation") == "MULTIPLY_TOTAL":
            new = round(max(old, 0.2 + 0.04 * max(0.0, d - 2)), 2)
            if rod["value"] != new:
                rod["value"] = new
                dirty = True
            if new > old:
                lifted.append(("rod durability", old, new))
        if dirty:
            with open(f, "w") as out:
                json.dump(mat, out, indent=2, sort_keys=True)
                out.write("\n")
        if lifted:
            changed.append((mid, round(d, 2), lifted))
    return changed


if __name__ == "__main__":
    import sys
    for row in limit_parts():
        if "--report" in sys.argv:
            print("limited %s %s %s: %s -> %s" % row)
    rows = difficulty_targets(rebaseline="--rebaseline" in sys.argv)
    if "--report" in sys.argv:
        for mid, d, tv, pct, lifted in sorted(rows, key=lambda r: -r[1]):
            print("raised %s (difficulty %s, traits %s, target %d%%): %s" % (
                mid, d, tv, round(pct * 100), ", ".join("%s %g -> %g" % x for x in lifted)))
    parts = part_targets(rebaseline="--rebaseline" in sys.argv)
    if "--report" in sys.argv:
        for mid, d, lifted in sorted(parts, key=lambda r: -r[1]):
            print("parts %s (difficulty %s): %s" % (mid, d, ", ".join("%s %g -> %g" % x for x in lifted)))
