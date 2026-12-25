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
#                         trait value: metal_difficulty.trait_value (ours priced by tools/trait_power.py)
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
# The materials the percentiles (and add_metals.py's tier ladder ranks) are measured among: every material of 0.37
# (2026-12). Frozen, so adding a mod doesn't
# move every other material's targets (new materials are balanced against this population, not part of it); add ids
# only for a deliberate rebalance.
POPULATION_FILE = os.path.join(HERE, "balance_population.json")
_FROZEN = json.load(open(POPULATION_FILE)) if os.path.exists(POPULATION_FILE) else {}
POPULATION = set(_FROZEN)
# and each member's difficulty as it was then (null for alloys, which get theirs from their metals): what the targets
# are measured against stays put when a member's own difficulty is corrected later (only that material moves, not
# everything measured against it)
FROZEN_DIFFICULTY = _FROZEN if isinstance(_FROZEN, dict) else {}


def population_difficulty(md, mid):
    """A population member's frozen difficulty; anything else's current one."""
    d = FROZEN_DIFFICULTY.get(mid)
    return d if d is not None else md.difficulty(mid)


def in_population(mid):
    return not POPULATION or mid in POPULATION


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


# ---------------------------------------------------------------- tiers
# The five stages players see (difficulty_info.BANDS): early game, mid game, late game, endgame, the very top. Next to
# its target among all metals, each metal or gem gets one among the metals of its own tier: the easiest material of a
# tier aims at the tier's 35th percentile, the hardest at its 65th, and alloys 15 points higher (two or more metals, a
# catalyst and the Gear Forge). It keeps the higher of the two. Within a tier, values far above the rest (more than
# 1.5 interquartile ranges past the upper quartile: Infinity, Eternium) are left out, and a tier with fewer than 8
# metals in a stat takes in its neighbours a quarter point at a time. Without this the very top, where 39 materials
# range from 13 to 108 attack, sat at the bottom of its own tier (2026-12, from a player's report).
TIERS = [(1.0, 1.75), (1.75, 2.75), (2.75, 3.75), (3.75, 4.75), (4.75, 5.0)]
TIER_LOW, TIER_HIGH = 0.35, 0.65
ALLOY_PREMIUM = 0.15
MIN_PEERS = 8


def tier_of(d):
    for i, (lo, hi) in enumerate(TIERS):
        if d <= hi + 1e-9:
            return i
    return len(TIERS) - 1


def tier_pairs(md, base, metals):
    """(difficulty, value before balancing) of every metal, by stat: what tier targets are measured against."""
    out = {}
    for mid in metals:
        d = population_difficulty(md, mid)
        if d is None or mid not in base:
            continue
        for st in FLOOR_STATS:
            v = base[mid].get(st)
            if isinstance(v, (int, float)) and v > 0:
                out.setdefault(st, []).append((d, v))
    return out


def tier_peers(pairs, stat, d):
    t = tier_of(d)
    lo, hi = TIERS[t]
    vals = [v for pd, v in pairs.get(stat, []) if tier_of(pd) == t]
    widen = 0.25
    while len(vals) < MIN_PEERS and widen <= 2:
        vals = [v for pd, v in pairs.get(stat, []) if lo - widen < pd <= hi + widen]
        widen += 0.25
    vals = sorted(vals)
    if len(vals) >= 4:
        q1, q3 = quantile(vals, 0.25), quantile(vals, 0.75)
        vals = [v for v in vals if v <= q3 + 1.5 * (q3 - q1)]
    return vals


def tier_target(pairs, stat, d, premium=0.0):
    """This stat's target among the metals of the tier difficulty d is in (0 if it has none)."""
    t = tier_of(d)
    lo, hi = TIERS[t]
    pos = max(0.0, min(1.0, (d - lo) / (hi - lo)))
    vals = tier_peers(pairs, stat, d)
    return tidy(stat, smooth_quantile(vals, TIER_LOW + (TIER_HIGH - TIER_LOW) * pos + premium)) if vals else 0.0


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
    population = {s: [before(mid, s) for mid in metals if in_population(mid) and isinstance(before(mid, s), (int, float))]
                  for s in FLOOR_STATS}
    values = {mid: md.trait_value(m["properties"]["silentgear:main"].get("traits", [])) for mid, (_, m) in every.items()
              if mid in md.METALS or mid in md.GEMS or mid in md.CLOTH}
    # gems are measured against the metals: the same population and the same middle trait value
    median_traits = quantile([v for k, v in values.items() if k in md.METALS and in_population(k)], 0.5)
    MIDDLE.clear()
    MIDDLE.update(middle_set(md, base, population))
    pairs = tier_pairs(md, base, [m for m in metals if in_population(m)])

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
            if mid not in md.CLOTH:
                target = max(target, tier_target(pairs, s, d))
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
    # a later step of a mod's own progression (metal_difficulty.MOD_ORDER) is never weaker than an earlier one in any
    # head stat (Oritech's Energite comes after Adamant), hides and other part materials aside
    for mod, steps in md.MOD_ORDER.items():
        for i in range(1, len(steps)):
            for mid in steps[i]:
                if mid not in every or mid in md.CLOTH or mid in md.PARTS:
                    continue
                f, mat = every[mid]
                main = mat["properties"]["silentgear:main"]
                lifted = []
                for st in FLOOR_STATS:
                    v = main.get(st)
                    prev = [every[e][1]["properties"]["silentgear:main"].get(st) for step in steps[:i] for e in step
                            if e in every and e not in md.CLOTH and e not in md.PARTS]
                    prev = [x for x in prev if isinstance(x, (int, float))]
                    if isinstance(v, (int, float)) and prev and max(prev) > v:
                        main[st] = float(max(prev))
                        lifted.append((st, v, max(prev)))
                if lifted:
                    pieces = {sl: main.get(f"armor/{sl}") for sl in ("helmet", "chestplate", "leggings", "boots")}
                    total = sum(x for x in pieces.values() if isinstance(x, (int, float)))
                    if total and abs(total - main.get("armor", 0)) > 0.05:
                        for sl, x in pieces.items():
                            if isinstance(x, (int, float)):
                                main[f"armor/{sl}"] = round(x * main["armor"] / total, 1)
                    with open(f, "w") as out:
                        json.dump(mat, out, indent=2, sort_keys=True)
                        out.write("\n")
                    changed.append((mid, round(md.difficulty(mid), 2), 0.0, 0.0, [(st + " (after " + mod + "'s earlier steps)", a, b) for st, a, b in lifted]))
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
    population = {(part, s): [base[m][part][s] for m in base if in_population(m) and s in base[m].get(part, {})]
                  for part, stats in PART_STATS.items() for s in stats}
    values = {mid: md.trait_value(m["properties"]["silentgear:main"].get("traits", [])) for mid, (_, m) in mats.items()
              if mid in md.METALS or mid in md.GEMS}
    median_traits = quantile([v for k, v in values.items() if k in md.METALS and in_population(k)], 0.5)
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


# ---------------------------------------------------------------- materials only used for parts
# metal_difficulty.PARTS: rods, bindings, grips, cords, linings, coatings, tips, settings and fletchings from mob drops,
# essences, cloth, strings, feathers... Each useful stat of each part is raised to the percentile its difficulty picks,
# measured against that same part and stat (and operation) on every other part material. Penalties
# (negative values) are left alone. Measured against the other part materials, not the metals. The few that are also an armor, elytra or arrowhead material have their head stats
# measured against each other (not the metals), so cheap hides stay light armor. Never lowered, worked out from the
# stats before balancing (part_baseline.json), and never below a listed ingredient's same part.
PART_MATERIAL_BASELINE = os.path.join(HERE, "part_material_baseline.json")
GOOD = {"durability", "armor_durability", "attack_damage", "magic_damage", "harvest_speed", "attack_speed", "draw_speed",
        "ranged_damage", "armor", "armor_toughness", "magic_armor", "knockback_resistance", "repair_efficiency",
        "enchantment_value", "projectile_speed", "projectile_accuracy"}
PART_HEAD_STATS = ("armor", "armor_toughness", "armor_durability", "magic_armor", "ranged_damage")


def part_material_targets(rebaseline=False):
    import sys
    sys.path.insert(0, HERE)
    import metal_difficulty as md
    files = {os.path.basename(f)[:-5]: f for f in glob.glob(os.path.join(MATS, "*.json"))}
    mats = {mid: json.load(open(f)) for mid, f in files.items()}
    base = {} if rebaseline or not os.path.exists(PART_MATERIAL_BASELINE) else json.load(open(PART_MATERIAL_BASELINE))
    metal_parts = json.load(open(PART_BASELINE)) if os.path.exists(PART_BASELINE) else {}
    added = False
    for mid in md.PARTS:
        if mid in base or mid not in mats:
            continue
        entry = {}
        for part, props in mats[mid]["properties"].items():
            vals = {k: (v["value"], v.get("operation")) if isinstance(v, dict) else (v, "VALUE") for k, v in props.items()
                    if isinstance(v, dict) and isinstance(v.get("value"), (int, float))
                    or part == "silentgear:main" and isinstance(v, (int, float))}
            if vals:
                entry[part] = vals
        base[mid] = entry
        added = True
    if added or rebaseline:
        with open(PART_MATERIAL_BASELINE, "w") as out:
            json.dump(base, out, indent=1, sort_keys=True)
            out.write("\n")

    def now(mid, part, stat):
        """(value, operation) of a part stat in the file as it is (other materials, already balanced or not)."""
        v = mats[mid]["properties"].get(part, {}).get(stat)
        if isinstance(v, dict) and isinstance(v.get("value"), (int, float)):
            return v["value"], v.get("operation")
        return None

    def before(mid, part, stat):
        if mid in md.PARTS:
            b = base.get(mid, {}).get(part, {}).get(stat)
            return tuple(b) if b else None
        b = metal_parts.get(mid, {}).get(part, {}).get(stat)  # metals and gems: their tip/coating/rod before balancing
        if isinstance(b, (int, float)):
            cur = now(mid, part, stat)
            return (b, cur[1]) if cur else None
        return now(mid, part, stat)
    # population of every part stat, by operation, over the part materials themselves (positive values only): metals
    # carry their own rods and coatings, so measuring a fishing-junk rod against them would lift it to metal level
    population = {}
    for mid, mat in mats.items():
        if mid not in md.PARTS or not in_population(mid):
            continue
        for part, props in mat["properties"].items():
            if part == "silentgear:main":
                continue
            for stat in props:
                if stat not in GOOD:
                    continue
                b = before(mid, part, stat)
                if b and b[0] > 0:
                    population.setdefault((part, stat, b[1]), []).append(b[0])
    armor_wearers = {mid for mid in md.PARTS
                     if any(k.startswith("armor/") and not k.startswith("armor_durability")
                            for k in base.get(mid, {}).get("silentgear:main", {}))}
    heads = {}
    for mid in md.PARTS:
        if not in_population(mid):
            continue
        for stat in PART_HEAD_STATS:
            if stat != "ranged_damage" and mid not in armor_wearers:
                continue  # armor measured among armor makers; arrowhead damage among every arrowhead
            b = base.get(mid, {}).get("silentgear:main", {}).get(stat)
            if b and b[0] > 0:
                heads.setdefault(stat, []).append(b[0])

    # part materials (bones, scales, spirits, bosses' drops...): a tip or coating at least as good as a typical metal's
    # or gem's of the same difficulty (within a quarter point, widened until at least MIN_PEERS), so a drop is never
    # a weak part for how hard it is to get. Rods stay measured among part materials only (fishing junk)
    hard_parts = ("silentgear:tip", "silentgear:coating")
    diff_file = os.path.join(HERE, "..", "src", "main", "resources", "assets", "silentcrossroads", "material_difficulty.json")
    known = json.load(open(diff_file)) if os.path.exists(diff_file) else {}
    peers = {}
    from alloy_defs import ALLOYS
    alloy_ids = {a.id for a in ALLOYS}  # alloys are restatted later, so the floor is measured against metals and gems
    for mid, mat in mats.items():
        if (mid in md.PARTS or mid in alloy_ids or "silentgear:main" not in mat["properties"] or mid not in known
                or not in_population(mid)):
            continue
        for part in hard_parts:
            for stat, v in mat["properties"].get(part, {}).items():
                if isinstance(v, dict) and isinstance(v.get("value"), (int, float)) and v["value"] > 0:
                    peers.setdefault((part, stat, v.get("operation")), []).append(
                        (FROZEN_DIFFICULTY.get(mid) or known[mid]["d"], v["value"]))

    def peer_floor(part, stat, op, d):
        widen = 0.25
        vals = sorted(v for pd, v in peers.get((part, stat, op), []) if abs(pd - d) <= widen)
        while len(vals) < MIN_PEERS and widen < 1.0:
            widen += 0.25
            vals = sorted(v for pd, v in peers.get((part, stat, op), []) if abs(pd - d) <= widen)
        if len(vals) < 3:
            return 0.0
        n = len(vals)
        return vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2

    def tidy_part(stat, op, v):
        if op in ("MULTIPLY_TOTAL", "MULTIPLY_BASE"):
            return round(v, 2)
        return float(round(v)) if stat in ("durability", "armor_durability") else round(v, 1)
    changed = []
    for mid in sorted(md.PARTS):
        if mid not in mats:
            continue
        mat, d = mats[mid], md.difficulty(mid)
        pct = 0.10 + 0.20 * (d - 1)
        lifted, dirty = [], False
        for part, props in mat["properties"].items():
            for stat, v in props.items():
                if part == "silentgear:main":
                    if stat not in PART_HEAD_STATS or not isinstance(v, (int, float)):
                        continue
                    b = base.get(mid, {}).get(part, {}).get(stat)
                    if not b or b[0] <= 0 or stat not in heads:
                        continue
                    if stat in ("armor", "armor_toughness", "magic_armor") and mid not in armor_wearers:
                        continue  # elytra wings and bow parts: no armor pieces, so their armor is not body armor
                    target = tidy_part(stat, "ADD", smooth_quantile(heads[stat], pct))
                    new = max(b[0], target)
                    if props[stat] != float(new):
                        props[stat] = float(new)
                        dirty = True
                    if new > b[0]:
                        lifted.append(("main " + stat, b[0], new))
                    continue
                if stat not in GOOD or not isinstance(v, dict):
                    continue
                b = before(mid, part, stat)
                if not b or b[0] <= 0 or (part, stat, b[1]) not in population:
                    continue
                target = tidy_part(stat, b[1], smooth_quantile(population[(part, stat, b[1])], pct))
                if part in hard_parts:
                    target = max(target, tidy_part(stat, b[1], peer_floor(part, stat, b[1], d)))
                new = max(b[0], target)
                if v["value"] != new:
                    v["value"] = float(new)
                    dirty = True
                if new > b[0]:
                    lifted.append((part.split(":")[1] + " " + stat, b[0], new))
        # armor pieces follow the armor value
        main = mat["properties"].get("silentgear:main", {})
        pieces = {sl: base.get(mid, {}).get("silentgear:main", {}).get(f"armor/{sl}") for sl in ("helmet", "chestplate", "leggings", "boots")}
        old_armor = (base.get(mid, {}).get("silentgear:main", {}).get("armor") or (0,))[0]
        if old_armor and isinstance(main.get("armor"), (int, float)):
            for sl, p in pieces.items():
                if p:  # by the change in armor (some source files' pieces do not add up to their armor value)
                    nv = round(p[0] * main["armor"] / old_armor, 1)
                    nv = int(nv) if nv == int(nv) and isinstance(p[0], int) else nv
                    if main.get(f"armor/{sl}") != nv:
                        main[f"armor/{sl}"] = nv
                        dirty = True
        if dirty:
            with open(files[mid], "w") as out:
                json.dump(mat, out, indent=2, sort_keys=True)
                out.write("\n")
        if lifted:
            changed.append((mid, round(d, 2), lifted))
    # never below a listed ingredient's same part
    done, order = set(), []

    def visit(mid):
        if mid in done:
            return
        done.add(mid)
        for ing in md.FROM.get(mid, []):
            visit(ing)
        order.append(mid)
    for mid in md.PARTS:
        visit(mid)
    for mid in order:
        if mid not in md.PARTS or mid not in mats:
            continue
        mat, lifted = mats[mid], []
        for ing in md.FROM.get(mid, []):
            if ing not in mats:
                continue
            for part, props in mat["properties"].items():
                if part == "silentgear:main":
                    continue
                for stat, v in props.items():
                    w = mats[ing]["properties"].get(part, {}).get(stat)
                    if stat in GOOD and isinstance(v, dict) and isinstance(w, dict) and v.get("operation") == w.get("operation") \
                            and isinstance(w.get("value"), (int, float)) and v.get("value", 0) > 0 and w["value"] > v["value"]:
                        lifted.append((part.split(":")[1] + " " + stat + " (from " + ing + ")", v["value"], w["value"]))
                        v["value"] = float(w["value"])
        if lifted:
            with open(files[mid], "w") as out:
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
    parts += part_material_targets(rebaseline="--rebaseline" in sys.argv)
    if "--report" in sys.argv:
        for mid, d, lifted in sorted(parts, key=lambda r: -r[1]):
            print("parts %s (difficulty %s): %s" % (mid, d, ", ".join("%s %g -> %g" % x for x in lifted)))
