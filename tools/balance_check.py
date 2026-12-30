"""Checks every balanced material after a build. generate_all.sh runs it last; it exits with an error on a hard
failure, so a bad balance never ships unnoticed. Run on its own:  python3 tools/balance_check.py [--verbose]

Hard failures (the build stops):
  - a stat on any part of any material below the last CurseForge release (RELEASE, the stats before balancing),
    except the heads of balance.MIDDLE
  - a Crossroads alloy below one of its own metals in a balanced stat, tip, coating or rod
  - armor pieces that don't add up to the material's armor value (balanced materials)
  - a crafted material scored easier than a listed ingredient (metal_difficulty.FROM), or weaker than it in a
    balanced head stat, tip, coating or rod
  - a metal set whose level doesn't match its difficulty, or a hard material without a set theme
  - a material file that isn't valid JSON, or a stat that is NaN
  - a later step of a mod's own progression (metal_difficulty.MOD_ORDER) weaker than an earlier one in a head stat
  - effort against reward (9): a head material or a part material's tips and coatings whose strength (its average
    percentile in the stats that matter) sits more than 30 points below its difficulty's percentile among all
    materials; or a metal, gem or alloy more than 15 points below where its tier puts it (balance.TIERS, measured
    against the metals of its tier before balancing, as the targets are)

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
# the materials as released in 0.36.4, before any balancing. Kept at 0.36.4 on purpose after 0.38.0 shipped: 0.38.1's
# measured sources lower a few materials below 0.38.0 (their sources turned out more plentiful), which was chosen
# over keeping them at their 0.38.0 stats (2026-12)
RELEASE = "815c380"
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
    # the frozen population, as balance.py measures it (new materials are measured against it, not part of it)
    pop = {s: [base[k].get(s, 0.0) for k in metals if k in base and balance.in_population(k)] for s in HEAD_STATS}
    balance.MIDDLE.update(balance.middle_set(md, base, pop))
    lowered = set(balance.MIDDLE)  # alloys keep their stats before balancing, whatever their metals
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
    # 10. a mod's own progression: no later step weaker than an earlier one in a head stat (hides and other part
    #     materials aside)
    for mod, steps in md.MOD_ORDER.items():
        for i in range(1, len(steps)):
            for mid in steps[i]:
                main = (mats.get(mid) or {}).get("properties", {}).get("silentgear:main")
                if not main or mid in md.CLOTH or mid in md.PARTS:
                    continue
                for e in [x for step in steps[:i] for x in step if x not in md.CLOTH and x not in md.PARTS]:
                    emain = (mats.get(e) or {}).get("properties", {}).get("silentgear:main", {})
                    for st in HEAD_STATS:
                        v, w = num(main.get(st)), num(emain.get(st))
                        if v is not None and w is not None and v < w - 1e-9:
                            fail.append(f"{mid} {st}: {v:g} is below {e}'s {w:g}, an earlier step of {mod}")
    # 9. effort against reward
    gaps = effort_vs_reward(mats, alloy_ids)
    for gap, kind, mid, d, power in gaps:
        if kind == "tips and coatings in its tier" and gap > 0.15:
            fail.append(f"{mid}: its tips and coatings beat only {round(power * 100)}% of metals' and gems' of difficulty "
                        f"{d:g} (at least half expected)")
        elif kind == "tier" and gap > 0.15:
            fail.append(f"{mid}: difficulty {d:g} puts it about {round(gap * 100)} points higher in its tier than its stats "
                        f"(they beat {round(power * 100)}% of the metals there)")
        elif kind in ("head", "tips and coatings") and gap > 0.30:
            fail.append(f"{mid}: harder to get than {round((power + gap) * 100)}% of materials, but stronger than only "
                        f"{round(power * 100)}% ({kind})")
    print("largest effort-against-reward gaps (points of percentile; 30 overall or 15 in the tier fails):")
    for gap, kind, mid, d, power in sorted(gaps, reverse=True)[:8]:
        print(f"  {gap * 100:+5.1f}  {mid} (difficulty {d:g}, {kind})")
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


def effort_vs_reward(mats, alloy_ids):
    """(gap, kind, id, difficulty, strength percentile) for every head material and every part material with a tip
    or coating: how far its strength sits below its difficulty, overall and within its tier."""
    import bisect
    import alloys as alloy_tools
    diff_file = os.path.join(ROOT, "src/main/resources/assets/silentcrossroads/material_difficulty.json")
    diff = {k: v["d"] for k, v in json.load(open(diff_file)).items()}
    head = ["attack_damage", "magic_damage", "armor", "armor_toughness", "durability", "harvest_speed"]
    parts = {"silentgear:tip": ["attack_damage", "durability"], "silentgear:coating": ["armor_toughness"]}

    def pct(vals, v):
        return (bisect.bisect_left(vals, v) + bisect.bisect_right(vals, v)) / 2 / len(vals)
    out = []
    # overall: head materials (not cloth, hides or other part materials) among each other
    heads = {m: j["properties"]["silentgear:main"] for m, j in mats.items() if m in diff and "silentgear:main" in j["properties"]
             and m not in md.CLOTH and m not in md.PARTS and (num(j["properties"]["silentgear:main"].get("durability")) or 0) > 0}
    # ranked against the frozen population, like balance.py's targets: adding materials doesn't move old ones' ranks
    ref = {m: p for m, p in heads.items() if balance.in_population(m)}
    pops = {s: sorted(num(p.get(s)) for p in ref.values() if num(p.get(s)) is not None) for s in head}
    ds = sorted(diff[m] for m in ref)
    for m, p in heads.items():
        ps = [pct(pops[s], num(p.get(s))) for s in head if num(p.get(s)) is not None]
        if ps:
            out.append((pct(ds, diff[m]) - sum(ps) / len(ps), "head", m, diff[m], sum(ps) / len(ps)))
    # overall: part materials' tips and coatings among every material's
    part_pops = {(pt, s): sorted(num(j["properties"][pt].get(s)) for m, j in mats.items() if pt in j["properties"]
                                 and balance.in_population(m)
                                 and (num(j["properties"][pt].get(s)) or 0) > 0) for pt, ss in parts.items() for s in ss}
    only = [m for m in mats if m in md.PARTS and m in diff]
    for m in only:
        props = mats[m]["properties"]
        ps = [pct(part_pops[(pt, s)], num(props[pt].get(s))) for pt, ss in parts.items() if pt in props
              for s in ss if (num(props[pt].get(s)) or 0) > 0]
        if ps:
            out.append((pct(ds, diff[m]) - sum(ps) / len(ps), "tips and coatings", m, diff[m], sum(ps) / len(ps)))
    # part materials' tips and coatings against the tips and coatings of metals and gems of about the same difficulty
    # (within a quarter point, widened until at least balance.MIN_PEERS): the gap is how far the average sits below
    # the middle of those, or how far the weakest stat sits below a quarter of the way up, whichever is more
    peer_parts = {}
    for m, j in mats.items():
        if (m in md.PARTS or m in alloy_ids or m not in diff or "silentgear:main" not in j["properties"]
                or not balance.in_population(m)):
            continue
        for pt, ss in parts.items():
            for s in ss:
                v = j["properties"].get(pt, {}).get(s)
                if (num(v) or 0) > 0:
                    peer_parts.setdefault((pt, s, v.get("operation") if isinstance(v, dict) else None), []).append((diff[m], num(v)))
    for m in only:
        props, d, ranks = mats[m]["properties"], diff[m], []
        for pt, ss in parts.items():
            for s in ss:
                v = props.get(pt, {}).get(s)
                if (num(v) or 0) <= 0:
                    continue
                key = (pt, s, v.get("operation") if isinstance(v, dict) else None)
                widen, vals = 0.25, []
                while widen <= 1.0:
                    vals = sorted(x for pd, x in peer_parts.get(key, []) if abs(pd - d) <= widen)
                    if len(vals) >= balance.MIN_PEERS:
                        break
                    widen += 0.25
                if len(vals) >= 3:
                    ranks.append(balance.rank(vals, num(v)))
        if ranks:
            mean = sum(ranks) / len(ranks)
            out.append((max(0.5 - mean, 0.25 - min(ranks)), "tips and coatings in its tier", m, d, mean))
    # within the tier: metals, gems and alloys against the metals of their tier before balancing
    base = json.load(open(balance.BASELINE))
    pairs = balance.tier_pairs(md, base, balance.head_metals())
    for m, p in heads.items():
        if m in alloy_tools.ENDGAME or m in balance.MIDDLE or (m not in alloy_ids and m not in md.METALS and m not in md.GEMS):
            continue
        d = diff[m]
        t = balance.tier_of(d)
        lo, hi = balance.TIERS[t]
        expected = balance.TIER_LOW + (balance.TIER_HIGH - balance.TIER_LOW) * max(0.0, min(1.0, (d - lo) / (hi - lo)))
        expected += balance.ALLOY_PREMIUM if m in alloy_ids else 0.0
        ps = []
        for s in head:
            v = num(p.get(s))
            vals = balance.tier_peers(pairs, s, d) if v and v > 0 else []
            if len(vals) >= 3:
                ps.append(balance.rank(vals, v))
        if ps:
            out.append((expected - sum(ps) / len(ps), "tier", m, d, sum(ps) / len(ps)))
    return out


if __name__ == "__main__":
    main()
