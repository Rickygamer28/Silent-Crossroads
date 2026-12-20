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
# A metal's stage (early, mid, late, endgame) says how hard it is to get. Some late and endgame metals had head stats far under
# the others at their stage: boss drops and late-progression metals at a third of their stage's durability. Each head
# stat below its floor is lifted to it; stats above it stay, so a metal keeps what it's good at. The floor is a
# quantile of that stat among all metals of the stage: the 35th percentile, or the median for boss and progression
# metals (HARD_MODS) at the late and endgame stages. Traits, tiers and the rest are untouched. Lifted values sit at
# the floor, which doesn't move the floor, so running this again changes nothing.
STAGES = ("basic", "intermediate", "advanced", "endgame")
FLOOR_STATS = ("durability", "armor_durability", "attack_damage", "magic_damage", "harvest_speed", "armor",
               "armor_toughness", "magic_armor", "ranged_damage")
FLOOR, HARD_FLOOR = 0.35, 0.5
HARD_MODS = {"cataclysm", "draconicevolution", "botania", "irons_spellbooks", "undergarden", "voidinspire",
             "twilightforest", "aether", "deeperdarker", "alexscaves", "timevortex", "bosses_of_mass_destruction",
             "mowziesmobs", "iceandfire", "born_in_chaos_v1", "malum", "forbidden_arcanus", "allthemodium",
             "bookofdragons", "eidolon_repraised", "occultism", "embers", "enderio", "mekanism", "evilcraft"}


def quantile(values, q):
    """The value at that rank (no interpolation: lifting lower values up to it leaves it where it is)."""
    values = sorted(values)
    return values[int((len(values) - 1) * q)] if values else 0.0


def stage_floors():
    index = json.load(open(os.path.join(HERE, "material_index.json")))
    metals = []
    for f in sorted(glob.glob(os.path.join(MATS, "*.json"))):
        mat = json.load(open(f))
        cats = mat.get("crafting", {}).get("categories", [])
        main = mat.get("properties", {}).get("silentgear:main", {})
        stage = next((c for c in STAGES if c in cats), None)
        if "metal" in cats and stage and isinstance(main.get("durability"), (int, float)) and main["durability"] > 0:
            metals.append((f, mat, stage))
    changed = []
    for stage in ("advanced", "endgame"):  # the stages where getting a metal takes real effort
        group = [(f, m) for f, m, st in metals if st == stage]
        stats = {s: [m["properties"]["silentgear:main"].get(s, 0) for _, m in group] for s in FLOOR_STATS}
        for f, mat in group:
            mid = os.path.basename(f)[:-5]
            if mid not in index:
                continue  # alloys: their stats come from their metals
            hard = stage in ("advanced", "endgame") and index[mid]["mod"] in HARD_MODS
            q = HARD_FLOOR if hard else FLOOR
            main = mat["properties"]["silentgear:main"]
            lifted = []
            for s in FLOOR_STATS:
                old = main.get(s)
                if not isinstance(old, (int, float)):
                    continue
                floor = quantile(stats[s], q)
                if old < floor:
                    main[s] = float(floor)
                    lifted.append((s, old, floor))
                    if s == "armor":  # the per-slot armor values follow the total
                        for slot in ("helmet", "chestplate", "leggings", "boots"):
                            key = f"armor/{slot}"
                            if isinstance(main.get(key), (int, float)) and old:
                                main[key] = round(main[key] * floor / old, 1)
            if lifted:
                with open(f, "w") as out:
                    json.dump(mat, out, indent=2, sort_keys=True)
                    out.write("\n")
                changed.append((mid, stage, index[mid]["mod"], hard, lifted))
    return changed


if __name__ == "__main__":
    import sys
    for row in limit_parts():
        if "--report" in sys.argv:
            print("limited %s %s %s: %s -> %s" % row)
    # repeat until nothing moves (lifting hard metals to the median can raise the 35th percentile once more), so
    # running the tool again changes nothing
    total = {}
    while True:
        rows = stage_floors()
        if not rows:
            break
        for mid, stage, mod, hard, lifted in rows:
            entry = total.setdefault(mid, (stage, mod, hard, {}))
            for stat, old, new in lifted:
                entry[3][stat] = (entry[3].get(stat, (old, new))[0], new)
    if "--report" in sys.argv:
        for mid, (stage, mod, hard, stats) in sorted(total.items(), key=lambda x: (STAGES.index(x[1][0]), x[0])):
            print("lifted %s (%s, %s%s): %s" % (mid, stage, mod, ", hard" if hard else "",
                                                ", ".join("%s %g -> %g" % (k, a, b) for k, (a, b) in stats.items())))
