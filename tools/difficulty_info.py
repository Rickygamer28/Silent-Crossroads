"""How hard each material is to get, for players: writes assets/silentcrossroads/material_difficulty.json (the JEI and
EMI difficulty pages read it, compat/RecipeViewerInfo.java) and the lang lines those pages use, and gives guide.py the
same facts in English (english()). Run after alloys.py --restat (it reads alloy_difficulty.json), before guide.py.

The facts come from metal_difficulty.py (the scores the balance uses): the score, where the material comes from (ore,
mob, chest, boss, fishing, crafted, farmed, machine-made, or an alloy), what it is made from or comes after, and
whether getting it takes time or means going somewhere dangerous.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import metal_difficulty as md  # noqa: E402

ROOT = os.path.join(HERE, "..", "src", "main", "resources")
NS = "silentcrossroads"
OUT = os.path.join(ROOT, f"assets/{NS}/material_difficulty.json")
# The scoring rules, for scoring other packs' materials in game (DifficultyData.java reads it): the same numbers as
# metal_difficulty.py, so a pack's material scores like one of ours from the same facts.
RULES_OUT = os.path.join(ROOT, f"assets/{NS}/difficulty_rules.json")
# A material nobody scored, estimated from its mining tier: roughly where our materials of that tier sit (iron tier
# early game, diamond mid game, netherite late game); a modded tier goes by its level hint (5 and up: endgame).
TIER_ESTIMATE = {"wood": 1.0, "stone": 1.0, "gold": 1.0, "iron": 1.5, "diamond": 2.5, "netherite": 3.5}
LEVEL_ESTIMATE = {"0": 1.0, "1": 1.0, "2": 1.5, "3": 2.5, "4": 3.5, "5": 4.5}

BANDS = [(1.75, "early game"), (2.75, "mid game"), (3.75, "late game"), (4.75, "endgame"), (5.0, "the very top")]
DIMS = {"overworld": "the Overworld", "nether": "the Nether", "end": "the End", "mod": "a mod's own dimension",
        "bumblezone": "the Bumblezone", "undergarden": "the Undergarden", "antarchy": "Antarchy's dimensions",
        "twilight": "the Twilight Forest", "aether": "the Aether", "mining": "the Mining dimension",
        "otherside": "the Otherside", "pastel": "Pastel's dimension"}
import compat_038 as _c38  # noqa: E402
DIMS.update(_c38.DIM_NAMES)
import compat_039 as _c39  # noqa: E402
DIMS.update(_c39.DIM_NAMES)
RARITY = {"common": "common", "uncommon": "uncommon", "rare": "rare"}
LANG = {
    "jei.silentcrossroads.difficulty": "Difficulty: %s of 5 (%s)",
    "jei.silentcrossroads.difficulty.source.ore": "Mined: %s ore in %s",
    "jei.silentcrossroads.difficulty.source.mob": "Dropped by mobs in %s",
    "jei.silentcrossroads.difficulty.source.chest": "Found in chests in %s",
    "jei.silentcrossroads.difficulty.source.boss": "A boss drop: %s",
    "jei.silentcrossroads.difficulty.source.fishing": "Caught by fishing",
    "jei.silentcrossroads.difficulty.source.crafted": "Crafted",
    "jei.silentcrossroads.difficulty.source.farmed": "Grown on a farm",
    "jei.silentcrossroads.difficulty.source.machine": "Made in a machine",
    "jei.silentcrossroads.difficulty.source.alloy": "An alloy of %s",
    "jei.silentcrossroads.difficulty.made_from": "Made from %s",
    "jei.silentcrossroads.difficulty.after": "Comes after %s",
    "jei.silentcrossroads.difficulty.danger": "Getting it means going somewhere dangerous",
    "jei.silentcrossroads.difficulty.time": "Takes time to gather",
    "jei.silentcrossroads.difficulty.more": "Its stats grow with how hard it is to get.",
    "jei.silentcrossroads.difficulty.source.custom": "Set by this modpack",
    "jei.silentcrossroads.difficulty.pack": "Scored by this modpack's difficulty file",
    "jei.silentcrossroads.difficulty.estimate": "Estimated from its mining tier (%s)",
    "jei.silentcrossroads.difficulty.more.other": "Silent Crossroads doesn't change this material's stats: the score only shows how hard it is to get.",
}
LANG.update({f"jei.silentcrossroads.difficulty.band.{i}": name for i, (_, name) in enumerate(BANDS, 1)})
LANG.update({f"jei.silentcrossroads.difficulty.dim.{k}": v for k, v in DIMS.items()})
LANG.update({f"jei.silentcrossroads.difficulty.rarity.{k}": v for k, v in RARITY.items()})
CRAFTED = ("crafted", "farmed", "machine")


def band(d):
    return next(i for i, (top, _) in enumerate(BANDS, 1) if d <= top + 1e-9)


def material_key(mid):
    from alloy_defs import EXTERNAL
    return f"material.silentgear.{mid}" if mid in EXTERNAL else f"material.{NS}.{mid}"


def alloys():
    path = os.path.join(HERE, "alloy_difficulty.json")
    return json.load(open(path)) if os.path.exists(path) else {}


def info(mid):
    """The facts for one material or alloy, or None if it isn't scored."""
    from alloy_defs import ALLOYS
    alloy = next((a for a in ALLOYS if a.id == mid), None)
    if alloy:
        d = alloys().get(mid, {}).get("difficulty") or md.alloy_difficulty(alloy)
        return {"d": d, "src": "alloy", "parents": [material_key(p) for p in alloy.parents]}
    entry = md.METALS.get(mid) or md.GEMS.get(mid) or md.CLOTH.get(mid) or md.PARTS.get(mid)
    if entry is None:
        return None
    source, detail, _depth, _gate, _note = entry
    out = {"d": md.difficulty(mid), "src": source}
    if source == "ore":
        out["dim"], out["rarity"] = detail
    elif source in ("mob", "chest"):
        out["dim"] = detail
    elif source == "boss":
        out["dim"], out["boss"] = detail[0], detail[2]
    ings = [material_key(f) for f in md.FROM.get(mid, [])]
    if ings:
        out["from" if source in CRAFTED else "after"] = ings
    dim = out.get("dim")
    if mid in md.DANGER or (source != "boss" and md.DIM_DANGER.get(dim)):
        out["danger"] = True
    if mid in md.TIME:
        out["time"] = True
    return out


def _names(keys, lang):
    names = [lang.get(k, k.rsplit(".", 1)[-1].replace("_", " ").title()) for k in keys]
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def english(mid, lang):
    """One line for the guide: "3.5 of 5 (late game): dropped by a boss, the Sacred Pontiff." or None."""
    x = info(mid)
    if not x:
        return None
    src = x["src"]
    if src == "ore":
        where = f"{RARITY[x['rarity']]} ore in {DIMS[x['dim']]}"
    elif src == "mob":
        where = f"dropped by mobs in {DIMS[x['dim']]}"
    elif src == "chest":
        where = f"found in chests in {DIMS[x['dim']]}"
    elif src == "boss":
        where = f"a boss drop ({x['boss']})"
    elif src == "fishing":
        where = "caught by fishing"
    elif src == "alloy":
        where = f"an alloy of {_names(x['parents'], lang)}"
    else:
        where = {"crafted": "crafted", "farmed": "grown on a farm", "machine": "made in a machine"}[src]
    if x.get("from"):
        lead = {"crafted": "made from ", "farmed": "grown from ", "machine": "made in a machine from "}[src]
        where = lead + _names(x["from"], lang)
    if x.get("after"):
        where += f", after {_names(x['after'], lang)}"
    extra = [w for k, w in (("danger", "somewhere dangerous"), ("time", "takes time")) if x.get(k)]
    if extra:
        where += f" ({', '.join(extra)})"
    return f"{x['d']:g} of 5 ({BANDS[band(x['d']) - 1][1]}): {where}."


def main():
    from alloy_defs import ALLOYS
    mats = sorted(set(md.METALS) | set(md.GEMS) | set(md.CLOTH) | set(md.PARTS))
    data = {}
    for mid in mats + [a.id for a in ALLOYS]:
        if not os.path.exists(os.path.join(ROOT, f"data/{NS}/silentgear_materials/{mid}.json")):
            continue
        x = info(mid)
        x["band"] = band(x["d"])
        data[mid] = x
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1, sort_keys=True)
        f.write("\n")
    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    lang.update(LANG)
    with open(lang_path, "w") as f:
        json.dump(lang, f, indent=2, sort_keys=True)
        f.write("\n")
    rules = {
        "ore": md.ORE, "boss": {str(k): v for k, v in md.BOSS.items()}, "mob": 2.0, "chest": 2.5, "fishing": 2.5,
        "dimensions": {k: {"entry": v, "danger": md.DIM_DANGER.get(k, 0.0), "lang": f"jei.{NS}.difficulty.dim.{k}"}
                       for k, v in md.DIM.items()},
        "step": 0.25, "steps_max": 1.0, "danger": 0.25, "time": 0.25, "after": 0.25,
        "bands": [top for top, _ in BANDS], "tiers": TIER_ESTIMATE, "level_hints": LEVEL_ESTIMATE,
    }
    with open(RULES_OUT, "w") as f:
        json.dump(rules, f, indent=1, sort_keys=True)
        f.write("\n")
    print(f"{len(data)} materials with a difficulty page")


if __name__ == "__main__":
    main()
