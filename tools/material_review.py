"""Step 7 of the trait rework: a per-mod look at every material's traits, with the problems a full pass should fix.

    python3 material_review.py              # summary of problems per mod
    python3 material_review.py alexsmobs    # every material of a mod, part by part, with its problems
    python3 material_review.py alloys       # the Crossroads alloys (six slots each: traits.ALLOY_SLOTS)
    python3 material_review.py --json out.json
    python3 material_review.py --check      # fails the build on any problem (generate_all.sh)

Problems it looks for, all on one part of one material:
  - redundant: one of our traits next to a Silent Gear trait that does the same thing (luck twice, armor twice ...)
  - wasted: durability or repair traits on a part that also has Unbreakable, which never loses durability
  - clashing: Heavy (slower) next to a trait that makes you faster, or Light next to Heavy
  - useless: Silent Gear's armor and curio traits on a tool-only part, or a trait on a fletching that isn't an arrow trait (Silent Gear arrows run no other trait effects)
  - borrowed: a trait that only loads with another mod, so without it the material quietly loses the trait
  - crowded: more than five traits on one part (set bonuses and Unbreakable not counted)
"""
import glob
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "src", "main", "resources")
NS = "silentcrossroads"
SG = "silentgear"

# our trait -> the Silent Gear traits that already give the same thing
SAME_AS_SG = {
    "charmed": {"lucky"}, "gilded": {"lucky"}, "regal_luster": {"lucky"},
    "scaled": {"bastion"}, "forged": {"bastion"},
    "grasp": {"reach"}, "overreach": {"reach"},
    "prosperous": {"fortunate"},
    "emberforged": {"fiery"}, "infernal_spirit": {"fiery"}, "ignis_vis": {"fiery"},
    "venomous": {"venom"},
    "swiftness": {"light"},
    "hardy": {"sturdy", "flexible"}, "polished": {"sturdy", "flexible"},
    "fiery_forge": {"flame_ward"},
    "gronckle_forged": {"light", "sturdy"},  # its own movement speed and durability chance
    # our self-repair traits next to Silent Gear's own self-repair
    "ichor_flow": {"renew"}, "primal_weave": {"renew"}, "aura_mend": {"renew"}, "vis_attuned": {"renew"},
    "void_hunger": {"renew"}, "starborn": {"renew", "cure_wither"},
    # immunities that already cover Silent Gear's cures
    "disjunction": {"cure_poison"}, "hazmat_grip": {"cure_poison"}, "antivenom": {"cure_poison"},
    "harbingers_bane": {"cure_wither"},
    "emperors_venom": {"venom"},  # strong poison already
    "quicksilver": {"venom"},  # poisons already
    "undead_bane": {"holy"},  # Holy is more damage to undead too
}
DURABILITY = {f"{SG}:{t}" for t in ("sturdy", "malleable", "flexible", "renew")} | {
    f"{NS}:{t}" for t in ("hardy", "polished", "aura_mend", "ichor_flow", "primal_weave", "vis_attuned", "void_hunger",
                          "mana_mend", "experience_mend", "moon_mend", "overgrown", "photosynthesis", "verdant",
                          "rooted", "heat_sink", "starborn", "empowered", "energite_cell", "energy_core",
                          "power_core", "overclocked")}
FASTER = {f"{NS}:{t}" for t in ("swiftness", "wind_rider", "stampede", "aer_cap", "aer_vis", "aerial_spirit",
                                "gronckle_forged", "beenergized", "fleet_footed")} | {f"{SG}:light"}


def arrow_traits():
    """Our traits that do something on an arrow (the hooks TraitEvents reads off an arrow's stack)."""
    out = set()
    for f in glob.glob(os.path.join(ROOT, "data", NS, "silentgear_traits", "*.json")) + \
            glob.glob(os.path.join(ROOT, "compat", "*", "data", NS, "silentgear_traits", "*.json")):
        effects = json.load(open(f, encoding="utf-8")).get("effects", [])
        if any(e.get("hook") in ("arrow_effect", "arrow_damage", "echo_mark") for e in effects):
            out.add(f"{NS}:{os.path.splitext(os.path.basename(f))[0]}")
    return out


ARROW = arrow_traits()
sys.path.insert(0, HERE)
from traits import ALLOY_SLOTS, SG_NOT_TOOL, TOOL_ONLY_PARTS  # noqa: E402


def trait_folders():
    """Our trait -> the folders it loads from: "" for the base data, else compat/<mod>."""
    out = defaultdict(set)
    for f in glob.glob(os.path.join(ROOT, "data", NS, "silentgear_traits", "*.json")):
        out[f"{NS}:{os.path.splitext(os.path.basename(f))[0]}"].add("")
    for f in glob.glob(os.path.join(ROOT, "compat", "*", "data", NS, "silentgear_traits", "*.json")):
        out[f"{NS}:{os.path.splitext(os.path.basename(f))[0]}"].add(f.replace(os.sep, "/").split("/compat/")[1].split("/")[0])
    return out


FOLDERS = trait_folders()
# mods that always come with another one, so their materials may use that mod's traits
NEEDS = {"apotheosis": {"apothic_attributes"}, "thaumadditions": {"thaumaturge"}, "thaumictwilight": {"thaumaturge"},
         "thaumaturge_tinkerer": {"thaumaturge"}, "thaumaturgetechcompats": {"thaumaturge"}}


def materials():
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "data", NS, "silentgear_materials", "*.json")) +
                    glob.glob(os.path.join(ROOT, "compat", "*", "data", NS, "silentgear_materials", "*.json"))):
        out.setdefault(os.path.splitext(os.path.basename(f))[0], json.load(open(f, encoding="utf-8")))
    return out


def problems(parts, mod=None, slots=5):
    found = []
    for part, traits in parts.items():
        for t, _ in traits:
            dirs = FOLDERS.get(t)
            if dirs and "" not in dirs and not dirs & ({mod} | NEEDS.get(mod, set())):
                found.append(("borrowed", part, f"{t.split(':')[1]} only loads with {', '.join(sorted(dirs))}"))
    for part, traits in parts.items():
        ids = {t for t, _ in traits}
        for ours, sg in SAME_AS_SG.items():
            for s in sg:
                if f"{NS}:{ours}" in ids and f"{SG}:{s}" in ids:
                    found.append(("redundant", part, f"{ours} and {SG}:{s} do the same thing"))
        if part in TOOL_ONLY_PARTS:
            worn = sorted(t.split(":")[1] for t in ids if t.startswith(SG + ":") and t.split(":")[1] in SG_NOT_TOOL)
            if worn:
                found.append(("useless", part, f"{', '.join(worn)} only work on armor or curios"))
        if part == "fletching" and ids - ARROW:
            found.append(("useless", part, f"{', '.join(sorted(t.split(':')[1] for t in ids - ARROW))} do nothing on an arrow"))
        if f"{NS}:unbreakable" in ids:
            waste = sorted(ids & DURABILITY)
            if waste:
                found.append(("wasted", part, f"{', '.join(w.split(':')[1] for w in waste)} next to Unbreakable"))
        if f"{SG}:heavy" in ids and ids & FASTER:
            found.append(("clashing", part, f"heavy next to {', '.join(sorted(x.split(':')[1] for x in ids & FASTER))}"))
        # set bonuses and Unbreakable cost the part nothing, so they don't count toward crowding
        counted = {t for t in ids if not t.split(":")[1].startswith("set_") and t != f"{NS}:unbreakable"}
        if len(counted) > slots:
            found.append(("crowded", part, f"{len(counted)} traits"))
    return found


def main():
    idx = json.load(open(os.path.join(HERE, "material_index.json"), encoding="utf-8"))
    alloys = {a["id"] for a in json.load(open(os.path.join(ROOT, "assets", NS, "alloys.json"), encoding="utf-8"))}
    by_mod, report = defaultdict(list), {}
    for mid, mat in materials().items():
        parts = {}
        for p, v in (mat.get("properties") or {}).items():
            if isinstance(v, dict) and v.get("traits"):
                parts[p.split(":")[1]] = [(t["trait"], t.get("level", 1)) for t in v["traits"]]
        mod = "alloys" if mid in alloys else idx.get(mid, {}).get("mod", "?")
        # an alloy may use any of its mods' traits, and has a sixth slot (traits.ALLOY_SLOTS)
        entry = {"material": mid, "mod": mod, "parts": parts,
                 "problems": [p for p in problems(parts, mod, ALLOY_SLOTS if mid in alloys else 5)
                              if not (mid in alloys and p[0] == "borrowed")]}
        by_mod[mod].append(entry)
        report[mid] = entry
    if "--check" in sys.argv:
        bad = [(m, k, p, t) for m, e in report.items() for k, p, t in e["problems"]]
        for m, k, p, t in bad:
            print(f"  FAIL {m} {p}: {k}: {t}")
        print(f"material review: {len(report)} materials, {len(bad)} problems")
        sys.exit(1 if bad else 0)
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if "--json" in sys.argv:
        json.dump(report, open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
        args = args[1:]
    if args:
        for mod in args:
            for e in by_mod.get(mod, []):
                print(e["material"])
                for p, ts in e["parts"].items():
                    print(f"  {p:9} " + ", ".join(t.split(":")[1] + ("" if lvl == 1 else f" {lvl}") +
                                                  ("" if t.startswith(NS) else "*") for t, lvl in ts))
                for kind, p, text in e["problems"]:
                    print(f"  ! {kind} ({p}): {text}")
        return
    counts = defaultdict(lambda: defaultdict(int))
    for mod, es in by_mod.items():
        for e in es:
            for kind, _, _ in e["problems"]:
                counts[mod][kind] += 1
    total = defaultdict(int)
    for mod in sorted(counts, key=lambda m: -sum(counts[m].values())):
        print(f"{mod:24} {len(by_mod[mod]):3} materials  " + ", ".join(f"{k} {v}" for k, v in sorted(counts[mod].items())))
        for k, v in counts[mod].items():
            total[k] += v
    print("total: " + ", ".join(f"{k} {v}" for k, v in sorted(total.items())))


if __name__ == "__main__":
    main()
