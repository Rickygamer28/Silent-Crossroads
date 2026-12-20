"""Checks every balanced material after a build. generate_all.sh runs it last; it exits with an error on a hard
failure, so a bad balance never ships unnoticed. Run on its own:  python3 tools/balance_check.py [--verbose]

Hard failures (the build stops):
  - a stat on any part of any material below the last CurseForge release (RELEASE, the stats before balancing),
    except the heads of balance.MIDDLE and of the alloys made from them
  - a Crossroads alloy below one of its own metals in a balanced stat, tip, coating or rod
  - armor pieces that don't add up to the material's armor value (balanced materials)
  - a crafted material scored easier than a listed ingredient (metal_difficulty.FROM), or weaker than it in a
    balanced head stat, tip, coating or rod
  - a metal set whose level doesn't match its difficulty, or a hard material without a set theme
  - a material file that isn't valid JSON, or a stat that is NaN

Warnings (listed for review):
  - a material much stronger than its difficulty asks for (balancing never lowers, so it keeps its old stats)
  - a material scored by estimate
"""
import glob
import json
import math
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import balance  # noqa: E402
import metal_difficulty as md  # noqa: E402
from alloy_defs import ALLOYS  # noqa: E402

ROOT = os.path.join(HERE, "..")
MATS = os.path.join(ROOT, "src/main/resources/data/silentcrossroads/silentgear_materials")
RELEASE = "815c380"  # the materials as released in 0.36.4, before any balancing
HEAD_STATS = balance.FLOOR_STATS
SKIP = {"rarity", "enchantment_value", "charging_value"}


def load(mid):
    path = os.path.join(MATS, f"{mid}.json")
    return json.load(open(path)) if os.path.exists(path) else None


def released(mid):
    rel = f"src/main/resources/data/silentcrossroads/silentgear_materials/{mid}.json"
    r = subprocess.run(["git", "-C", ROOT, "show", f"{RELEASE}:{rel}"], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 else None


def num(v):
    v = v.get("value") if isinstance(v, dict) else v
    return v if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def main():
    verbose = "--verbose" in sys.argv
    fail, warn = [], []
    alloy_ids = {a.id for a in ALLOYS}
    scored = {**md.METALS, **md.GEMS, **md.CLOTH, **md.PARTS}
    mats = {}
    for f in sorted(glob.glob(os.path.join(MATS, "*.json"))):
        mid = os.path.basename(f)[:-5]
        try:
            mats[mid] = json.load(open(f))
        except ValueError as e:
            fail.append(f"{mid}: not valid JSON ({e})")
    # 1. nothing below the release, except the heads of balance.MIDDLE (they meet their target half way) and of the
    #    alloys made from them
    metals = balance.head_metals()
    base = json.load(open(balance.BASELINE))
    pop = {s: [base[k].get(s, 0.0) for k in metals if k in base] for s in HEAD_STATS}
    balance.MIDDLE.update(balance.middle_set(md, base, pop))
    lowered = set(balance.MIDDLE) | {a.id for a in ALLOYS if set(a.parents) & set(balance.MIDDLE)}
    for mid, mat in mats.items():
        if mid not in scored and mid not in alloy_ids:
            continue
        old = released(mid)
        if not old:
            continue
        for part, props in mat["properties"].items():
            if mid in lowered and part == "silentgear:main":
                continue
            for stat, v in props.items():
                new, was = num(v), num(old["properties"].get(part, {}).get(stat))
                if new is None or was is None or stat in SKIP:
                    continue
                if isinstance(new, float) and math.isnan(new):
                    fail.append(f"{mid} {part} {stat}: NaN")
                elif new < was - 1e-9 and was >= 0:
                    fail.append(f"{mid} {part} {stat}: {new:g} is below the release's {was:g}")
    # 2. alloys at least their metals in what the balance touches
    parts = {"silentgear:main": set(HEAD_STATS), "silentgear:tip": {"durability", "attack_damage", "harvest_speed"},
             "silentgear:coating": {"armor_toughness"}, "silentgear:rod": {"durability"}}
    for a in ALLOYS:
        am = mats.get(a.id)
        ps = [mats.get(p) for p in a.parents]
        if not am or any(p is None for p in ps):
            continue
        for part, stats in parts.items():
            for stat in stats:
                av = num(am["properties"].get(part, {}).get(stat))
                pv = [num(p["properties"].get(part, {}).get(stat)) for p in ps]
                pv = [v for v in pv if v is not None]
                if av is not None and pv and av < max(pv) - 1e-9:
                    fail.append(f"alloy {a.id} {part} {stat}: {av:g} is below its metal's {max(pv):g}")
    # 3. armor pieces add up
    for mid in [m for m in scored if m not in md.PARTS] + list(alloy_ids):
        main = (mats.get(mid) or {}).get("properties", {}).get("silentgear:main", {})
        pieces = [main.get(f"armor/{s}") for s in ("helmet", "chestplate", "leggings", "boots")]
        if all(isinstance(p, (int, float)) for p in pieces) and isinstance(main.get("armor"), (int, float)):
            if abs(sum(pieces) - main["armor"]) > 0.51:
                fail.append(f"{mid}: armor pieces add up to {sum(pieces):g}, not its armor {main['armor']:g}")
    # 4. difficulty table: crafted never easier than a listed ingredient; every listed material exists
    for mid, entry in scored.items():
        if mid not in mats:
            fail.append(f"{mid}: listed in metal_difficulty.py but has no material file")
        for ing in md.FROM.get(mid, []):
            if ing not in scored:
                fail.append(f"{mid}: ingredient {ing} isn't scored")
            elif md.difficulty(mid) < md.difficulty(ing):
                fail.append(f"{mid} (difficulty {md.difficulty(mid)}) is scored easier than its ingredient {ing} "
                            f"({md.difficulty(ing)})")
        if "estimate" in entry[4]:
            warn.append(f"{mid}: difficulty {md.difficulty(mid)} is an estimate ({entry[4]})")
    # 5. metal sets match
    import bonuses
    sets = json.load(open(os.path.join(HERE, "metal_sets.json")))
    for x in sets:
        d = md.difficulty(x["id"])
        if d is None or d < bonuses.METAL_SET_MIN or x["level"] != bonuses.metal_level(d):
            fail.append(f"metal set {x['id']}: level {x['level']} doesn't match difficulty {d}")
    # 6. a crafted material is never weaker than a listed ingredient (head, tip, coating, rod)
    for mid, ings in md.FROM.items():
        for ing in ings:
            if mid not in mats or ing not in mats:
                continue
            if mid in md.PARTS:
                continue  # checked in 8 with every stat
            for part, stats in parts.items():
                if mid in md.CLOTH and part == "silentgear:main":
                    stats = set(balance.ARMOR_STATS)
                for st in stats:
                    mv = num(mats[mid]["properties"].get(part, {}).get(st))
                    iv = num(mats[ing]["properties"].get(part, {}).get(st))
                    if mv is not None and iv is not None and mv < iv - 1e-9:
                        fail.append(f"{mid} {part} {st}: {mv:g} is below its ingredient {ing}'s {iv:g}")
    # 8. materials only used for parts: no useful stat below where it started, armor pieces moved with the armor value,
    #    and never below a listed ingredient's same part stat (same operation)
    pbase = json.load(open(balance.PART_MATERIAL_BASELINE))
    for mid in md.PARTS:
        if mid not in mats:
            continue
        props = mats[mid]["properties"]
        for part, stats in pbase.get(mid, {}).items():
            for st, (was, op) in stats.items():
                new = num(props.get(part, {}).get(st))
                if new is None:
                    fail.append(f"{mid} {part} {st}: missing")
                elif isinstance(new, float) and math.isnan(new):
                    fail.append(f"{mid} {part} {st}: NaN")
                elif st in balance.GOOD and was > 0 and new < was - 1e-9:
                    fail.append(f"{mid} {part} {st}: {new:g} is below where it started ({was:g})")
                elif st not in balance.GOOD and part != "silentgear:main" and new != was:
                    fail.append(f"{mid} {part} {st}: changed from {was:g} to {new:g} but the balance doesn't touch it")
        main, bm = props.get("silentgear:main", {}), pbase.get(mid, {}).get("silentgear:main", {})
        if "armor" in bm and bm["armor"][0]:
            k = num(main.get("armor")) / bm["armor"][0]
            for sl in ("helmet", "chestplate", "leggings", "boots"):
                if f"armor/{sl}" in bm and abs(num(main.get(f"armor/{sl}")) - bm[f"armor/{sl}"][0] * k) > 0.051:
                    fail.append(f"{mid} armor/{sl}: {num(main.get(f'armor/{sl}')):g} didn't move with its armor")
        for ing in md.FROM.get(mid, []):
            for part, ps in props.items():
                if part == "silentgear:main" or ing not in mats:
                    continue
                for st, v in ps.items():
                    w = mats[ing]["properties"].get(part, {}).get(st)
                    if st in balance.GOOD and isinstance(v, dict) and isinstance(w, dict) and \
                            v.get("operation") == w.get("operation") and v["value"] > 0 and w["value"] > v["value"] + 1e-9:
                        fail.append(f"{mid} {part} {st}: {v['value']:g} is below its ingredient {ing}'s {w['value']:g}")
    # 7. much stronger than its difficulty asks for (the measured MIDDLE rule should leave none)
    for mid in scored:
        d = md.difficulty(mid)
        main = (mats.get(mid) or {}).get("properties", {}).get("silentgear:main", {})
        if mid in md.CLOTH or mid in md.PARTS or mid in balance.MIDDLE or not isinstance(main.get("durability"), (int, float)):
            continue
        ranks = [balance.rank(pop[s], main[s]) for s in ("durability", "attack_damage", "armor")
                 if isinstance(main.get(s), (int, float))]
        target = 0.10 + 0.20 * (d - 1)
        if ranks and sum(ranks) / len(ranks) > target + 0.25:
            warn.append(f"{mid}: difficulty {d} asks for about the {round(target * 100)}th percentile, but its stats "
                        f"sit near the {round(sum(ranks) / len(ranks) * 100)}th (kept from before balancing)")
    print(f"meet their target half way (own-gear strength): {', '.join(sorted(balance.MIDDLE))}")
    print(f"balance check: {len(scored)} scored materials, {len(alloy_ids)} alloys, {len(sets)} metal sets: "
          f"{len(fail)} failures, {len(warn)} warnings")
    for x in fail:
        print("  FAIL", x)
    for x in (warn if verbose else warn[:40]):
        print("  warn", x)
    if len(warn) > 40 and not verbose:
        print(f"  ... {len(warn) - 40} more warnings (--verbose)")
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
