"""Audit of the traits on Silent Crossroads materials, for the trait rework. Reads the generated data (materials,
traits, lang) and changes nothing.

  python3 tools/trait_audit.py [OUT.json]
  python3 tools/trait_audit.py --check      (generate_all.sh: fails if a trait sits on a part where it can't work,
                                            or a material names one of our traits that has no file)

It sorts each of our traits by what it really does, then lists what a rework should look at: traits that do the same
thing, traits used once, traits nothing uses, traits on parts where they can never work, materials whose traits are
the same as another's or only Silent Gear's generic ones, and which mods have a mechanic of their own. Alloys are
counted apart (their traits are a later step of the rework). Prints a summary; OUT.json gets every list in full.
"""
import collections
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "src", "main", "resources")
NS = "silentcrossroads"

sys.path.insert(0, HERE)
from alloy_defs import ALLOYS  # noqa: E402

ALLOY_IDS = {a.id for a in ALLOYS}

# what each effect type does, from the effect classes (trait/*.java) and Silent Gear's effect types
KIND_OF_EFFECT = {
    "silentgear:attribute": "stat", "silentgear:number_property_modifier": "stat", "silentgear:durability": "stat",
    "silentgear:enchantment": "stat", "silentgear:fireproof": "stat",
    "silentcrossroads:conditional_damage": "damage", "silentcrossroads:on_hit": "damage",
    "silentcrossroads:damage_reduction": "defence", "silentgear:negate_damage": "defence",
    "silentgear:wielder_effect": "potion", "silentcrossroads:conditional_wielder_effect": "potion",
    "silentgear:target_effect": "potion", "silentgear:cancel_effects": "potion",
}
# anything else (mod hooks, reveal, repair, magnet, bonus drops, mining speed, second wind...) is a mechanic
RANK = {"mechanic": 4, "potion": 3, "damage": 2, "defence": 1, "stat": 0}

# which gear each part goes on (Silent Gear 4): where a trait on that part can take effect
PART_GEAR = {
    "tip": {"tool"}, "rod": {"tool"}, "binding": {"tool"}, "grip": {"tool"}, "cord": {"ranged"}, "fletching": {"arrow"},
    "main": {"tool", "armor", "ranged"}, "coating": {"tool", "armor", "ranged"}, "lining": {"armor"}, "setting": {"curio"},
}
# which gear an effect type can work from
EFFECT_GEAR = {
    "silentcrossroads:damage_reduction": {"armor"},       # incoming damage, once per armor piece
    "silentgear:negate_damage": {"armor"},
    "silentcrossroads:conditional_damage": {"tool", "ranged", "arrow"},  # on attack
    "silentcrossroads:on_hit": {"tool", "ranged", "arrow"},
    "silentgear:target_effect": {"tool", "ranged", "arrow"},
    "silentgear:block_mining_speed": {"tool"}, "silentgear:bonus_drops": {"tool"},
}
CONDITION_GEAR = {
    "silentgear:armor": {"armor"}, "silentgear:curio": {"curio"}, "silentgear:tool": {"tool", "ranged"},
    "silentgear:harvest_tool": {"tool"}, "silentgear:weapon": {"tool", "ranged"}, "silentgear:melee_weapon": {"tool"},
    "silentgear:ranged_weapon": {"ranged"},
}
WIELDER_KEYS = {"silentgear:armor": "armor", "silentgear:curio": "curio", "silentgear:tool": "tool",
                "silentgear:all": None, "silentgear:weapon": "tool", "silentgear:harvest_tool": "tool"}


def load(pattern):
    out = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "data", NS, pattern)) +
                    glob.glob(os.path.join(ROOT, "compat", "*", "data", NS, pattern))):
        out.setdefault(os.path.splitext(os.path.basename(f))[0], json.load(open(f, encoding="utf-8")))
    return out


def condition_gear(conds):
    """The gear a trait's own conditions allow, or None for any."""
    allowed = None
    for c in conds:
        kinds = set()
        if c.get("type") == "silentgear:gear_type":
            kinds = CONDITION_GEAR.get(c.get("gear_type"), set())
        elif c.get("type") == "silentgear:or":
            for v in c.get("values", []):
                if v.get("type") == "silentgear:gear_type":
                    kinds |= CONDITION_GEAR.get(v.get("gear_type"), set())
        else:
            continue
        allowed = kinds if allowed is None else allowed & kinds
    return allowed


ATTRIBUTE_GEAR = {"armor": {"armor"}, "curio": {"curio"}, "tool": {"tool", "ranged"}, "harvest_tool": {"tool"},
                  "weapon": {"tool", "ranged"}, "melee_weapon": {"tool"}, "ranged_weapon": {"ranged"}}


def effect_gear(e):
    if e.get("type") == "silentgear:attribute":
        # keys are "<gear type>/<slot>": "armor/armor" only works on armor, "all/any" anywhere
        gear = set()
        for key in (e.get("attribute_modifiers") or {}):
            kinds = ATTRIBUTE_GEAR.get(key.split("/")[0])
            if kinds is None:
                return None
            gear |= kinds
        return gear or None
    if e.get("type") == "silentgear:wielder_effect":
        keys = set((e.get("potion_effects") or {}).keys())
        if not keys or any(WIELDER_KEYS.get(k, "?") is None for k in keys):
            return None
        return {WIELDER_KEYS.get(k) for k in keys if WIELDER_KEYS.get(k)} or None
    return EFFECT_GEAR.get(e.get("type"))


def shape(e):
    """An effect without its numbers: what it does and to what (for near duplicates)."""
    def number(v):
        return isinstance(v, (int, float)) and not isinstance(v, bool) or (
            isinstance(v, list) and v and all(isinstance(i, (int, float)) for i in v))

    def strip(x):
        if isinstance(x, dict):
            # an id as the key ("minecraft:looting": [1, 2, 3]) is what the effect is about: keep it, not its numbers
            kept = {k: (True if number(v) else strip(v)) for k, v in sorted(x.items()) if not number(v) or ":" in k}
            # levels written out one by one ("1": [...], "2": [...]): keep what the first level does
            if kept and all(k.isdigit() for k in kept):
                return kept[min(kept, key=int)]
            return kept
        if isinstance(x, list):
            return [strip(v) for v in x if not number(v)]
        return x
    return json.dumps(strip(e), sort_keys=True)


def target_of(e):
    """What a damage or defence effect is about, for grouping into families."""
    c = e.get("condition") or {}
    for k in ("target_tag", "attacker_tag", "damage_type_tag"):
        if k in e:
            return f"{k}={e[k]}"
    if c.get("kind") not in (None, "always"):
        return f"when={c['kind']}"
    if e.get("per_armor_point"):
        return "armored targets"
    if e.get("target_in_water"):
        return "targets in water"
    if e.get("projectiles_only"):
        return "projectiles"
    if e.get("melee_only"):
        return "melee"
    return "always"


def main():
    lang = json.load(open(os.path.join(ROOT, "assets", NS, "lang", "en_us.json"), encoding="utf-8"))
    traits = load("silentgear_traits/*.json")
    materials = load("silentgear_materials/*.json")
    index = json.load(open(os.path.join(HERE, "material_index.json"), encoding="utf-8"))

    def name(tid):
        ns, path = tid.split(":", 1)
        return lang.get(f"trait.{ns}.{path}") or path.replace("_", " ").title()

    # ---- what each of our traits does
    info = {}
    for tid, d in traits.items():
        effects = d.get("effects", [])
        kinds = [KIND_OF_EFFECT.get(e.get("type"), "mechanic") for e in effects] or ["stat"]
        kind = max(kinds, key=RANK.get)
        gear = condition_gear(d.get("conditions", []))
        egear = None
        for e in effects:
            g = effect_gear(e)
            if g is None:
                egear = None
                break
            egear = g if egear is None else egear | g
        works_on = gear if egear is None else (egear if gear is None else gear & egear)
        hooks = sorted({e.get("hook") for e in effects if e.get("hook")})
        info[f"{NS}:{tid}"] = {"name": name(f"{NS}:{tid}"), "kind": kind, "works_on": sorted(works_on) if works_on else None,
                               "hooks": hooks, "max_level": d.get("max_level"),
                               "shape": "|".join(sorted(shape(e) for e in effects)),
                               "exact": json.dumps(effects, sort_keys=True),
                               "targets": sorted({target_of(e) for e in effects
                                                  if KIND_OF_EFFECT.get(e.get("type")) in ("damage", "defence")})}

    # ---- where traits are used
    uses = collections.defaultdict(list)         # trait -> [(material, part, level)]
    mat_traits = {}                               # material -> {trait}
    mismatches = []
    for mid, d in materials.items():
        ts = set()
        for part_key, props in (d.get("properties") or {}).items():
            part = part_key.split(":", 1)[1]
            for t in (props.get("traits") or []) if isinstance(props, dict) else []:
                tid = t["trait"] if isinstance(t, dict) else t
                lvl = t.get("level", 1) if isinstance(t, dict) else 1
                uses[tid].append((mid, part, lvl))
                ts.add(tid)
                w = info.get(tid, {}).get("works_on")
                if w is not None and part in PART_GEAR and not (set(w) & PART_GEAR[part]):
                    mismatches.append({"material": mid, "part": part, "trait": tid, "trait_name": info[tid]["name"],
                                       "works_on": w, "part_goes_on": sorted(PART_GEAR[part]), "alloy": mid in ALLOY_IDS})
        mat_traits[mid] = ts

    # a material naming one of our traits that has no file: Silent Gear can't load it
    undefined = sorted({(m, t) for t, us in uses.items() if t.startswith(NS + ":") and t not in info
                        for m, _, _ in us})

    base = {m for m in materials if m not in ALLOY_IDS}

    def used_by(tid, only_base=True):
        return sorted({m for m, _, _ in uses.get(tid, []) if not only_base or m in base})

    ours = sorted(info)
    kinds = collections.Counter(info[t]["kind"] for t in ours)
    unused = [t for t in ours if not uses.get(t)]
    one_off = [t for t in ours if len({m for m, _, _ in uses.get(t, [])}) == 1]

    exact = collections.defaultdict(list)
    near = collections.defaultdict(list)
    for t in ours:
        exact[info[t]["exact"]].append(t)
        near[info[t]["shape"]].append(t)
    duplicates = [sorted(v) for v in exact.values() if len(v) > 1]
    near_dups = [sorted(v) for k, v in near.items() if len(v) > 1 and sorted(v) not in duplicates]

    families = collections.defaultdict(list)
    for t in ours:
        if info[t]["kind"] in ("damage", "defence"):
            for tg in info[t]["targets"]:
                families[(info[t]["kind"], tg)].append(t)

    sets = collections.defaultdict(list)
    for m in sorted(base):
        if mat_traits[m]:
            sets[tuple(sorted(mat_traits[m]))].append(m)
    same_sets = [{"traits": list(k), "materials": v} for k, v in sets.items() if len(v) > 1]
    generic_only = sorted(m for m in base if mat_traits[m] and all(t.startswith("silentgear:") for t in mat_traits[m]))
    no_traits = sorted(m for m in base if not mat_traits[m])

    per_mod = collections.defaultdict(lambda: {"materials": 0, "mechanics": set(), "ours": set(), "generic": set()})
    for m in base:
        mod = (index.get(m) or {}).get("mod", "?")
        pm = per_mod[mod]
        pm["materials"] += 1
        for t in mat_traits[m]:
            if t.startswith(NS + ":"):
                pm["ours"].add(t)
                if info.get(t, {}).get("kind") == "mechanic":
                    pm["mechanics"].add(t)
            else:
                pm["generic"].add(t)
    mods = {k: {"materials": v["materials"], "mechanics": sorted(v["mechanics"]), "our_traits": len(v["ours"]),
                "generic_traits": len(v["generic"])} for k, v in sorted(per_mod.items())}
    no_mechanic = sorted(k for k, v in mods.items() if not v["mechanics"])

    generic = collections.Counter()
    for m in base:
        for t in mat_traits[m]:
            if t.startswith("silentgear:"):
                generic[t] += 1

    report = {
        "counts": {"materials": len(base), "alloys": len(ALLOY_IDS), "our_traits": len(ours), "kinds": dict(kinds),
                   "unused": len(unused), "one_off": len(one_off), "exact_duplicate_groups": len(duplicates),
                   "near_duplicate_groups": len(near_dups), "part_mismatches": len(mismatches),
                   "materials_sharing_a_set": sum(len(s["materials"]) for s in same_sets),
                   "generic_only_materials": len(generic_only), "no_trait_materials": len(no_traits),
                   "mods": len(mods), "mods_without_a_mechanic": len(no_mechanic)},
        "traits": {t: {**{k: v for k, v in info[t].items() if k not in ("shape", "exact")},
                       "used_by": used_by(t), "used_by_alloys": [m for m in used_by(t, False) if m in ALLOY_IDS]}
                   for t in ours},
        "unused": unused,
        "one_off": [{"trait": t, "name": info[t]["name"], "kind": info[t]["kind"], "material": used_by(t, False)[0]}
                    for t in one_off],
        "exact_duplicates": duplicates,
        "near_duplicates": near_dups,
        "families": [{"kind": k[0], "target": k[1], "traits": sorted(v)} for k, v in
                     sorted(families.items(), key=lambda kv: -len(kv[1]))],
        "part_mismatches": mismatches,
        "same_trait_sets": same_sets,
        "generic_only_materials": generic_only,
        "no_trait_materials": no_traits,
        "generic_use": dict(generic.most_common()),
        "mods": mods,
        "mods_without_a_mechanic": no_mechanic,
    }

    c = report["counts"]
    print(f"trait audit: {c['our_traits']} of our traits on {c['materials']} materials (+{c['alloys']} alloys)")
    print("  by what they do: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items(), key=lambda kv: -RANK[kv[0]])))
    print(f"  unused {c['unused']}, used once {c['one_off']}, exact duplicate groups {c['exact_duplicate_groups']},"
          f" near duplicate groups {c['near_duplicate_groups']}")
    print(f"  on a part where they can't work: {c['part_mismatches']}")
    print(f"  materials sharing a trait set: {c['materials_sharing_a_set']}, generic traits only:"
          f" {c['generic_only_materials']}, no traits: {c['no_trait_materials']}")
    print(f"  mods without a mechanic of their own: {c['mods_without_a_mechanic']} of {c['mods']}")
    args = [a for a in sys.argv[1:] if a != "--check"]
    if args:
        json.dump(report, open(args[0], "w", encoding="utf-8"), indent=1)
        print(f"  full lists in {args[0]}")
    # every compat/<mod> folder must be in CompatPacks.MODS, or its data never loads
    java = open(os.path.join(HERE, "..", "src", "main", "java", "io", "github", "rickygamer28", NS, "CompatPacks.java"),
                encoding="utf-8").read()
    listed = set(re.findall(r'"([a-z0-9_]+)"', java.split("MODS = List.of(", 1)[1].split(");", 1)[0]))
    unlisted = sorted(d for d in os.listdir(os.path.join(ROOT, "compat")) if d not in listed)
    if "--check" in sys.argv and (mismatches or undefined or unlisted):
        for d in unlisted:
            print(f"  FAIL compat/{d} is not in CompatPacks.MODS, so its data never loads")
        for m in mismatches:
            print(f"  FAIL {m['material']} {m['part']}: {m['trait_name']} only works on {', '.join(m['works_on'])}")
        for m, t in undefined:
            print(f"  FAIL {m}: names {t}, which has no trait file")
        sys.exit(1)


if __name__ == "__main__":
    main()
