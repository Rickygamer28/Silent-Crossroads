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
# Each head stat below its target value (that percentile among all metals, alloys included, read off a smoothed
# curve: smooth_quantile) is raised to it; no stat
# is lowered. Everything is worked out from the stats before balancing (tools/metal_baseline.json), so running this
# again gives the same result. After changing a material's own stats, run with --rebaseline.
STAGES = ("basic", "intermediate", "advanced", "endgame")
FLOOR_STATS = ("durability", "armor_durability", "attack_damage", "magic_damage", "harvest_speed", "armor",
               "armor_toughness", "magic_armor", "ranged_damage")
ARMOR_STATS = ("armor_durability", "armor", "armor_toughness", "magic_armor")
# Own-gear strength (measured): a material whose stats before balancing sit well above what its difficulty asks for
# (its durability, attack and armor average more than MIDDLE_MARGIN above its target percentile, or
# MIDDLE_MARGIN_OWN_GEAR for a material that copies its own mod's gear) took them from its
# own mod's very strong gear (Allthemodium, Mystical Agriculture, Gobber) or had them from the start. Where a stat is
# above its target it meets it half way instead of keeping it. These are the only materials balancing lowers
# (balance_check.py allows it for them and the alloys made from them). New materials sort themselves out.
# Materials that copy their own mod's gear (native_gear.NATIVE, add_metals.ENDGAME) are a known cause, so their line
# is lower than the line for any other material.
MIDDLE_MARGIN = 0.25
MIDDLE_MARGIN_OWN_GEAR = 0.14
MIDDLE = set()  # filled by middle_set() each run


def own_gear():
    import native_gear
    import add_metals
    return set(native_gear.NATIVE) | set(add_metals.ENDGAME)


def middle_set(md, base, population):
    """The materials that meet their target half way (see MIDDLE_MARGIN)."""
    own = own_gear()
    out = set()
    for mid, stats in base.items():
        d = md.difficulty(mid)
        if d is None or mid in md.CLOTH or mid not in {**md.METALS, **md.GEMS}:
            continue
        ranks = [rank(population[s], stats[s]) for s in ("durability", "attack_damage", "armor")
                 if isinstance(stats.get(s), (int, float)) and s in population]
        margin = MIDDLE_MARGIN_OWN_GEAR if mid in own else MIDDLE_MARGIN
        if ranks and sum(ranks) / len(ranks) > 0.10 + 0.20 * (d - 1) + margin:
            out.add(mid)
    return out
BASELINE = os.path.join(HERE, "metal_baseline.json")


def quantile(values, q):
    """The value at that rank (no interpolation)."""
    values = sorted(values)
    return values[int((len(values) - 1) * max(0.0, min(1.0, q)))] if values else 0.0


def smooth_quantile(values, q):
    """The value at that rank on a smoothed curve through all the values: a moving average (over 15% of them) of their
    logarithms, interpolated between ranks. The raw list jumps where many endgame materials share one value (3,885
    durability at the 75th percentile, 8,100 at the 80th), so a quarter point of difficulty could double a stat; on
    the curve stats climb steadily, and the very top still reaches the strongest materials."""
    import math
    values = sorted(values)
    n = len(values)
    if not n:
        return 0.0
    logs = [math.log1p(max(0.0, v)) for v in values]
    w = max(3, int(n * 0.15)) // 2
    smooth = [sum(logs[max(0, i - w):i + w + 1]) / len(logs[max(0, i - w):i + w + 1]) for i in range(n)]
    for i in range(1, n):
        smooth[i] = max(smooth[i], smooth[i - 1])
    x = (n - 1) * max(0.0, min(1.0, q))
    i = int(x)
    j = min(i + 1, n - 1)
    return math.expm1(smooth[i] + (smooth[j] - smooth[i]) * (x - i))


def tidy(stat, v):
    """Rounded the way the materials are written: whole durability, armor and magic armor in halves, ranged damage
    in tenths, everything else in halves."""
    if stat in ("durability", "armor_durability"):
        return float(round(v))
    if stat == "ranged_damage":
        return round(v, 1)
    return round(v * 2) / 2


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
    MIDDLE.clear()
    MIDDLE.update(middle_set(md, base, population))

    def level(m, seen=()):
        return 1 + max([level(x, seen + (m,)) for x in md.FROM.get(m, []) if x not in seen and x in every] or [0])

    def category(m):
        cats = every[m][1].get("crafting", {}).get("categories", [])
        return "metal" if "metal" in cats else "gem" if "gem" in cats else "cloth"
    changed = []
    # ingredients first, so an upgrade can be held at least level with what it's made from
    for mid, (f, mat) in sorted(every.items(), key=lambda kv: (level(kv[0]), kv[0])):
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
            target = smooth_quantile(population[s], pct + 0.5 * (r - mean_rank))
            if mid in MIDDLE and old > target:
                new = tidy(s, max(target, (old + target) / 2))
            else:
                new = max(old, tidy(s, target))
            if main.get(s) != new:
                main[s] = float(new)
                dirty = True
            if new > old:
                lifted.append((s, old, new))
        # an upgrade is never weaker than a listed ingredient of the same kind (metal from metal, gem from gem) that
        # isn't harder to get: each of its stats is at least that ingredient's
        for ing in md.FROM.get(mid, []):
            if ing not in every or category(ing) != category(mid) or (md.difficulty(ing) or 0) > d:
                continue
            ing_main = every[ing][1]["properties"]["silentgear:main"]
            for s in ranks:
                floor = ing_main.get(s)
                if isinstance(floor, (int, float)) and floor > main.get(s, 0):
                    old = before(mid, s)
                    main[s] = float(floor)
                    dirty = True
                    lifted = [x for x in lifted if x[0] != s] + ([(s, old, floor)] if floor > old else [])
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
    # a crafted material is never weaker than a listed ingredient (metal_difficulty.FROM): its traits can pull its
    # targets a little below the ingredient's, so it takes the ingredient's value where that is higher
    done, order = set(), []

    def visit(mid):
        if mid in done:
            return
        done.add(mid)
        for ing in md.FROM.get(mid, []):
            visit(ing)
        order.append(mid)
    for mid in md.FROM:
        visit(mid)
    for mid in order:
        if mid not in every or not md.FROM.get(mid):
            continue
        f, mat = every[mid]
        main = mat["properties"]["silentgear:main"]
        lifted = []
        for ing in md.FROM[mid]:
            if ing not in every:
                continue
            imain = every[ing][1]["properties"]["silentgear:main"]
            for st in (ARMOR_STATS if mid in md.CLOTH else FLOOR_STATS):
                iv, v = imain.get(st), main.get(st)
                if isinstance(iv, (int, float)) and isinstance(v, (int, float)) and iv > v:
                    main[st] = float(iv)
                    lifted.append((st, v, iv))
        if lifted:
            pieces = {sl: main.get(f"armor/{sl}") for sl in ("helmet", "chestplate", "leggings", "boots")}
            total = sum(v for v in pieces.values() if isinstance(v, (int, float)))
            if total and abs(total - main.get("armor", 0)) > 0.05:
                for sl, v in pieces.items():
                    if isinstance(v, (int, float)):
                        main[f"armor/{sl}"] = round(v * main["armor"] / total, 1)
            with open(f, "w") as out:
                json.dump(mat, out, indent=2, sort_keys=True)
                out.write("\n")
            changed.append((mid, round(md.difficulty(mid), 2), 0.0, 0.0, [(st + " (from " + "/".join(md.FROM[mid]) + ")", a, b) for st, a, b in lifted]))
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
                target = smooth_quantile(population[(part, st)], pct)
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
    # and, like heads, a crafted material's tip, coating and rod are never below a listed ingredient's
    done, order = set(), []

    def visit(mid):
        if mid in done:
            return
        done.add(mid)
        for ing in md.FROM.get(mid, []):
            visit(ing)
        order.append(mid)
    for mid in md.FROM:
        visit(mid)
    for mid in order:
        if mid not in mats or not md.FROM.get(mid):
            continue
        f, mat = mats[mid]
        lifted = []
        for ing in md.FROM[mid]:
            if ing not in mats:
                continue
            for part in list(PART_STATS) + ["silentgear:rod"]:
                stats = PART_STATS.get(part, ("durability",))
                mine, theirs = mat["properties"].get(part, {}), mats[ing][1]["properties"].get(part, {})
                for st in stats:
                    a, b = mine.get(st), theirs.get(st)
                    if isinstance(a, dict) and isinstance(b, dict) and a.get("operation") == b.get("operation") \
                            and isinstance(b.get("value"), (int, float)) and b["value"] > a.get("value", 0):
                        lifted.append((part.split(":")[1] + " " + st, a["value"], b["value"]))
                        a["value"] = float(b["value"])
        if lifted:
            with open(f, "w") as out:
                json.dump(mat, out, indent=2, sort_keys=True)
                out.write("\n")
            changed.append((mid, round(md.difficulty(mid), 2), lifted))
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
