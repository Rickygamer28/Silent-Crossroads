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
    every = {**metals, **gems}
    base = {} if rebaseline or not os.path.exists(BASELINE) else json.load(open(BASELINE))
    # the alloys are in the population too, at their stats before alloys.py --restat raises them with their metals,
    # so the restat never moves a metal's target
    from alloy_defs import ALLOYS
    for mid in list(md.METALS) + list(md.GEMS) + [a.id for a in ALLOYS]:
        if mid in every and mid not in base:
            main = every[mid][1]["properties"]["silentgear:main"]
            base[mid] = {k: v for k, v in main.items() if isinstance(v, (int, float)) and (k in FLOOR_STATS or k.startswith("armor/"))}
    with open(BASELINE, "w") as out:
        json.dump(base, out, indent=1, sort_keys=True)
        out.write("\n")

    def before(mid, stat):
        main = every[mid][1]["properties"]["silentgear:main"]
        return base.get(mid, {}).get(stat, main.get(stat, 0)) if mid in base else main.get(stat, 0)
    population = {s: [before(mid, s) for mid in metals if isinstance(before(mid, s), (int, float))] for s in FLOOR_STATS}
    values = {mid: md.trait_value(m["properties"]["silentgear:main"].get("traits", [])) for mid, (_, m) in every.items()
              if mid in md.METALS or mid in md.GEMS}
    # gems are measured against the metals: the same population and the same middle trait value
    median_traits = quantile([v for k, v in values.items() if k in md.METALS], 0.5)
    changed = []
    for mid, (f, mat) in every.items():
        d = md.difficulty(mid)
        if d is None:
            continue  # alloys: their stats come from their metals
        main = mat["properties"]["silentgear:main"]
        pct = 0.10 + 0.20 * (d - 1) - max(-0.08, min(0.08, 0.01 * (values[mid] - median_traits)))
        ranks = {s: rank(population[s], before(mid, s)) for s in FLOOR_STATS if isinstance(before(mid, s), (int, float))}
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
        if "armor" in ranks and before(mid, "armor"):
            for slot in ("helmet", "chestplate", "leggings", "boots"):
                key = f"armor/{slot}"
                if key in base.get(mid, {}):
                    v = round(base[mid][key] * main["armor"] / before(mid, "armor"), 1)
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
