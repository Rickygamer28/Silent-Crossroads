"""How strong each of our traits is, on one scale, so traits can be compared and evened out.

    python3 trait_power.py                 # every trait's power per level, strongest first, with outliers marked
    python3 trait_power.py --json out.json
    python3 trait_power.py --check         # fails when a trait is far outside the band (generate_all.sh)
    python3 trait_power.py --materials     # materials whose traits are far off for how hard they are to get

One point is roughly what 1% more damage dealt, or 1% less damage taken, is worth all the time. Each effect is scored
from what it does, times how often its condition holds (night about half the time, a thunderstorm rarely) and how
many enemies it applies to (undead are common, one boss is rare). Utility (night vision, reach, luck, repairs, more
drops) is priced in the same points by hand. It is a yardstick, not a simulation: it exists to catch traits that are
several times stronger or weaker than the rest, not to tell 4 points from 5.
"""
import glob
import json
import os
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "src", "main", "resources")
NS = "silentcrossroads"

# how much of the time a condition holds
UPTIME = {
    "always": 1.0, "night": 0.45, "day": 0.55, "raining": 0.15, "storming": 0.04, "in_water": 0.1, "in_lava": 0.03,
    "sunlight": 0.4, "open_sky": 0.5, "open_sky_night": 0.2, "dark": 0.25, "sneaking": 0.08, "sprinting": 0.25,
    "falling": 0.08, "low_health": 0.12, "moonlight": 0.2, "full_moon": 0.06, "in_nether": 0.15, "in_end": 0.1,
    "on_block": 0.4, "near_block": 0.2,
}
# how many of the enemies you fight a target tag covers
TARGETS = {
    "minecraft:undead": 0.35, "minecraft:arthropod": 0.1, "minecraft:illager": 0.05, "minecraft:aquatic": 0.08,
    f"{NS}:nether_mobs": 0.15, f"{NS}:end_mobs": 0.1, f"{NS}:fire_immune": 0.1, f"{NS}:ice_creatures": 0.05,
    f"{NS}:dragons": 0.03, f"{NS}:undergarden_mobs": 0.05, f"{NS}:arthropods": 0.1, f"{NS}:illagers": 0.05,
}
TARGETS["c:bosses"] = 0.1  # few, but they're the fights top gear is made for
TARGET_DEFAULT = 0.03  # a single boss or a small family
# share of incoming damage of a type
DAMAGE_TYPES = {
    "minecraft:is_fire": 0.1, "minecraft:is_explosion": 0.05, "minecraft:is_fall": 0.1,
    "minecraft:witch_resistant_to": 0.08, "minecraft:is_freezing": 0.02, "minecraft:is_drowning": 0.02,
    "minecraft:is_projectile": 0.25, "minecraft:is_lightning": 0.01,
}
# a potion effect on you, per amplifier level, while it lasts
ON_YOU = {
    "minecraft:strength": 20, "minecraft:resistance": 20, "minecraft:regeneration": 12, "minecraft:absorption": 10,
    "minecraft:health_boost": 8, "minecraft:saturation": 10, "minecraft:speed": 6, "minecraft:haste": 6,
    "minecraft:fire_resistance": 8, "minecraft:invisibility": 4, "minecraft:conduit_power": 4,
    "minecraft:night_vision": 3, "minecraft:water_breathing": 3, "minecraft:slow_falling": 3, "minecraft:luck": 3,
    "minecraft:jump_boost": 2, "minecraft:dolphins_grace": 2, "minecraft:hero_of_the_village": 1,
}
ON_YOU_DEFAULT = 4
# being immune to an effect
IMMUNE = {
    "minecraft:wither": 4, "minecraft:poison": 3, "minecraft:weakness": 3, "minecraft:slowness": 3,
    "minecraft:mining_fatigue": 3, "minecraft:darkness": 2, "minecraft:blindness": 2, "minecraft:hunger": 1,
    "minecraft:nausea": 1, "minecraft:levitation": 1,
}
IMMUNE_DEFAULT = 2
# a potion effect on what you hit: points per second it lasts, per amplifier level
ON_TARGET = {
    "minecraft:wither": 1.2, "minecraft:poison": 1.2, "minecraft:instant_damage": 4, "minecraft:weakness": 1.0,
    "minecraft:slowness": 0.8, "minecraft:levitation": 0.8, "minecraft:blindness": 0.5, "minecraft:darkness": 0.3,
    "minecraft:nausea": 0.3, "minecraft:mining_fatigue": 0.3, "minecraft:glowing": 0.2, "minecraft:hunger": 0.2,
}
ON_TARGET_DEFAULT = 0.5
ON_TARGET_CAP = 12  # an effect re-applied on every hit doesn't stack forever
# attributes: points per unit of the value
ATTRIBUTES = {
    "minecraft:generic.attack_damage": 10,  # +1 on a mid-game weapon of about 10 damage "minecraft:generic.attack_speed": 100,
    "minecraft:generic.movement_speed": 80, "minecraft:generic.armor": 4, "minecraft:generic.armor_toughness": 3,
    "minecraft:generic.knockback_resistance": 20, "minecraft:generic.luck": 3, "minecraft:generic.max_health": 4,
    "minecraft:player.block_interaction_range": 3, "minecraft:player.entity_interaction_range": 6,
    "minecraft:generic.attack_knockback": 6, "minecraft:player.block_break_speed": 60,
    "minecraft:generic.jump_strength": 10, "minecraft:generic.safe_fall_distance": 1,
    "minecraft:player.mining_efficiency": 0.3, "minecraft:generic.oxygen_bonus": 2,
}
# other mods' attributes, points per unit (their scales differ a lot: max mana in tens, spell power in fractions)
ATTRIBUTES.update({
    "irons_spellbooks:spell_power": 60, "irons_spellbooks:max_mana": 0.04, "irons_spellbooks:mana_regen": 20,
    "irons_spellbooks:cooldown_reduction": 50, "irons_spellbooks:cast_time_reduction": 30,
    "irons_spellbooks:spell_resist": 50, "irons_spellbooks:summon_damage": 30,
    "apothic_attributes:dodge_chance": 100, "apothic_attributes:life_steal": 60, "apothic_attributes:crit_chance": 50,
    "apothic_attributes:crit_damage": 30, "apothic_attributes:armor_pierce": 2, "apothic_attributes:armor_shred": 60,
    "apothic_attributes:overheal": 20, "apothic_attributes:prot_pierce": 2, "apothic_attributes:prot_shred": 60,
    "apothic_attributes:arrow_damage": 60, "apothic_attributes:arrow_velocity": 20, "apothic_attributes:draw_speed": 30,
    "apothic_attributes:cold_damage": 8, "apothic_attributes:fire_damage": 8,  # magic damage per hit, plus slow or fire
    "apothic_attributes:current_hp_damage": 250,
    "apothic_attributes:healing_received": 40, "apothic_attributes:mining_speed": 40, "apothic_attributes:experience_gained": 30,
    "ars_nouveau:ars_nouveau.perk.max_mana": 0.25, "ars_nouveau:ars_nouveau.perk.mana_regen": 2,
    "ars_nouveau:ars_nouveau.perk.spell_damage": 3, "thaumaturge:vis_discount": 40,
    "minecraft:generic.burning_time": -10, "minecraft:generic.water_movement_efficiency": 6,
    "minecraft:player.sneaking_speed": 10, "minecraft:generic.fall_damage_multiplier": -10,
    "minecraft:player.submerged_mining_speed": 3, "minecraft:generic.step_height": 2,
})
SCHOOL_POWER = 30  # one of Iron's spell schools (fire_spell_power ...)
ATTRIBUTE_MULTIPLIED_DEFAULT = 60  # another mod's attribute, multiplied (spell power, mana regen...)
ATTRIBUTE_ADD_DEFAULT = 2
ENCHANTMENTS = {
    "minecraft:looting": 4, "minecraft:fortune": 6, "minecraft:fire_aspect": 5, "minecraft:sharpness": 6,
    "minecraft:efficiency": 4, "minecraft:unbreaking": 3, "minecraft:mending": 6, "minecraft:protection": 4,
    "minecraft:silk_touch": 3, "minecraft:knockback": 1.5, "minecraft:smite": 2, "minecraft:bane_of_arthropods": 1,
    "minecraft:feather_falling": 2, "minecraft:luck_of_the_sea": 2, "minecraft:lure": 2,
}
ENCHANTMENT_DEFAULT = 2
# mod_hook mechanics: points at level 2, from the hook's numbers (f = effect json)
HOOKS = {
    "overcharge": lambda f: 100 * f.get("value_per_level", 0) / max(1, f.get("amount", 5)) * 0.8,
    "lucky_strike": lambda f: 100 * f.get("value_per_level", 0) * f.get("amount", 0.5),
    "static_discharge": lambda f: 3 * f.get("value_per_level", 0),
    "kill_effect": lambda f: ON_YOU.get(f.get("effect"), ON_YOU_DEFAULT) * f.get("interval_seconds", 4) / 12,
    "wisdom": lambda f: 30 * f.get("value_per_level", 0),
    "bountiful": lambda f: 20 * f.get("value_per_level", 0),
    "trophy_hunter": lambda f: 10 * f.get("value_per_level", 0),
    "meat_grinder": lambda f: 20 * f.get("value_per_level", 0),
    "feeding_frenzy": lambda f: 100 * f.get("value_per_level", 0) * 1.5,
    "arrow_damage": lambda f: 100 * f.get("value_per_level", 0) * 0.8,
    "arrow_effect": lambda f: min(ON_TARGET_CAP, ON_TARGET.get(f.get("effect"), ON_TARGET_DEFAULT)
                                  * (1 + f.get("amount", 0)) * f.get("value_per_level", 0)),
    "grievous": lambda f: 1.5 * f.get("interval_seconds", 2),
    "dispel": lambda f: 15 * f.get("value_per_level", 0),
    "ward_shell": lambda f: 1.5 * f.get("value_per_level", 0),
    "catch": lambda f: 15 * f.get("value_per_level", 0),
    "lucky_catch": lambda f: 20 * f.get("value_per_level", 0),
    "reel": lambda f: 10 * f.get("value_per_level", 0),
    "hearty": lambda f: 15 * f.get("value_per_level", 0),
    "riposte": lambda f: 30 * f.get("value_per_level", 0),
    "antler_charge": lambda f: 10 * f.get("value_per_level", 0),
    "echo_mark": lambda f: 0.3 * f.get("value_per_level", 0),
    "tail_drop": lambda f: 1.0 * f.get("value_per_level", 0),
    "shell_retreat": lambda f: 1.0 * f.get("value_per_level", 0),
    "heat_sink": lambda f: 1.0 * f.get("value_per_level", 0),
    "zero_g": lambda f: 8 * f.get("value_per_level", 0),  # a second of Levitation at level 2, like an on-hit effect
    "deadeye": lambda f: 100 * f.get("value_per_level", 0) * 0.8,  # up to three steps, two on a typical shot
    "point_blank": lambda f: 100 * f.get("value_per_level", 0) * 0.5,  # close shots only
    "steady_aim": lambda f: 100 * f.get("value_per_level", 0) * 0.5,  # while sneaking
    "fletcher": lambda f: 30 * f.get("value_per_level", 0),
    "champion_bane": lambda f: 40 * f.get("value_per_level", 0),  # bosses and elites only
    "capturing": lambda f: 400 * f.get("value_per_level", 0),
    "cannon_blast": lambda f: 3 * f.get("value_per_level", 0) * 8 / max(2, f.get("amount", 6)),  # Static Discharge's scale
}
HOOKS["energy_effect"] = lambda f: ON_YOU.get(f.get("effect"), ON_YOU_DEFAULT)
FLAT_HOOKS = {"kill_effect", "energy_effect"}  # the effect is level I at trait level 1, level II after
HOOK_DEFAULT = 4  # a mechanic with no numbers to read (Kindling, Deep Freeze, Recall ...)
SECOND_WIND = 6


def condition_uptime(effect):
    cond = effect.get("condition") or {}
    return UPTIME.get(cond.get("kind", "always"), 0.2)


def effect_power(e, level):
    """Points for one effect of a trait at a level."""
    t = e.get("type", "").split(":")[-1]
    if t == "conditional_damage":
        share = TARGETS.get(e.get("target_tag"), TARGET_DEFAULT) if e.get("target_tag") else 1.0
        if e.get("target_in_water"):
            share *= 0.1
        if e.get("target_burning"):
            share *= 0.2
        if e.get("per_armor_point"):
            bonus = min(e["bonus_per_level"] * level * 6, e.get("max_bonus", 1.0)) * 0.6
        else:
            bonus = e.get("bonus_per_level", 0) * level
        return 100 * bonus * condition_uptime(e) * share
    if t == "damage_reduction":
        if e.get("attacker_tag"):
            share = TARGETS.get(e["attacker_tag"], TARGET_DEFAULT)
        elif e.get("projectiles_only") or e.get("projectiles"):
            share = 0.3
        elif e.get("melee_only") or e.get("melee"):
            share = 0.6
        else:
            share = 1.0
        return 100 * share * level * (e.get("reduction_per_level", 0) + e.get("dodge_chance_per_level", 0))
    if t == "negate_damage":
        return 100 * DAMAGE_TYPES.get(e.get("damage_type_tag"), 0.03) * min(1.0, e.get("negated_damage_scale", 0) * level)
    if t == "conditional_wielder_effect":
        amp = e.get("amplifier", 0) + (level - 1 if e.get("scale_amplifier") else 0) + 1
        return ON_YOU.get(e.get("effect"), ON_YOU_DEFAULT) * amp * condition_uptime(e)
    if t == "wielder_effect":
        total = 0.0
        for gear, lst in (e.get("potion_effects") or {}).items():
            for p in lst:
                lv = p.get("levels", [1])
                amp = lv[min(level, len(lv)) - 1] if lv else 1
                total = max(total, ON_YOU.get(p.get("effect"), ON_YOU_DEFAULT) * amp)
        return total
    if t == "cancel_effects":
        return sum(IMMUNE.get(x, IMMUNE_DEFAULT) for x in e.get("cleared_effects", e.get("effects", [])))
    if t == "target_effect":
        by = (e.get("effects_by_level") or {})
        total = 0.0
        for gear, levels in by.items():
            lst = levels.get(str(min(level, max(int(k) for k in levels))), [])
            total = max(total, sum(min(ON_TARGET_CAP, ON_TARGET.get(p["id"], ON_TARGET_DEFAULT) * (p.get("amplifier", 0) + 1)
                                       * p.get("duration", 20) / 20) for p in lst))
        return total
    if t == "attribute":
        # one gear at a time: the same attribute under several gear keys counts once, at its best
        best = {}
        for key, mods in (e.get("attribute_modifiers") or {}).items():
            for m in mods:
                vals = m.get("values", [0])
                v = vals[min(level, len(vals)) - 1]
                per = ATTRIBUTES.get(m["attribute"])
                if per is None and m["attribute"].endswith("_spell_power"):
                    per = SCHOOL_POWER
                if per is None:
                    if "multiplied" in m.get("operation", ""):
                        per = ATTRIBUTE_MULTIPLIED_DEFAULT
                    else:  # guess from the size of the number
                        per = 0.05 if abs(v) >= 5 else ATTRIBUTE_ADD_DEFAULT if abs(v) >= 1 else 50
                a = m["attribute"]
                best[a] = per * v if a not in best else max(best[a], per * v)
        return sum(best.values())
    if t == "enchantment":
        total = 0.0
        for ench, lv in (e.get("enchantments") or {}).items():
            total += ENCHANTMENTS.get(ench, ENCHANTMENT_DEFAULT) * lv[min(level, len(lv)) - 1]
        return total
    if t == "durability":
        # negative scale saves durability; positive costs extra wear, which counts against the trait
        sign = 1 if e.get("effect_scale", 0) < 0 else -0.5
        return sign * 60 * e.get("activation_chance", 0) * level
    if t == "conditional_repair":
        return 30 / max(1, e.get("interval_ticks", 200) / 20) * e.get("amount", 1) * condition_uptime(e) * level ** 0.5
    if t == "reveal":
        return 1 + e.get("range_per_level", 0) * level * condition_uptime(e) * 0.2
    if t == "on_hit":
        kind = e.get("kind")
        v = e.get("value_per_level", 0) * level
        return {"life_steal": 80 * v, "pull": 2, "gravity_well": 3}.get(kind, 3) * condition_uptime(e)
    if t == "mod_hook":
        fn = HOOKS.get(e.get("hook"))
        value = fn(e) if fn else HOOK_DEFAULT
        # kill effects grow from level I to level II (capped there in Java); charged effects stay at level I
        if e.get("hook") == "energy_effect":
            return value  # always level I
        return value * min(level, 2) if e.get("hook") in FLAT_HOOKS else value * level
    if t == "second_wind":
        return SECOND_WIND
    return 2.0  # something we can't read: count it as a small utility


def load_traits():
    out = {}
    for f in glob.glob(os.path.join(ROOT, "data", NS, "silentgear_traits", "*.json")) + \
            glob.glob(os.path.join(ROOT, "compat", "*", "data", NS, "silentgear_traits", "*.json")):
        out.setdefault(os.path.splitext(os.path.basename(f))[0], json.load(open(f, encoding="utf-8")))
    return out


def power(trait, level):
    """A trait's points at a level: its effects added up, drawbacks counting against."""
    return sum(effect_power(e, level) for e in trait.get("effects", []))


YARDSTICK_LEVEL = 2  # traits are compared at level 2 (mid game), or their max when lower


def typical(trait):
    """A trait's points at level 2 (or its max level when that is lower): how strong it is where most gear has it.
    Immunities and other effects that don't grow with level are compared fairly this way."""
    return power(trait, min(YARDSTICK_LEVEL, max(1, trait.get("max_level", 3))))


# the band a trait's points at level 2 should sit in; set bonuses, Unbreakable and the curse-like traits aside
BAND = (1.5, 18.0)  # a quarter of the median to three times it
# utility traits whose worth isn't in points (seeing, breathing, sneaking unseen, small repairs): no lower bound
UTILITY = {"shade", "sky_walker", "mermaids_grace", "searing", "lava_strider", "tidecaller", "bioluminescent",
           "hibernate", "farsight", "echolocation", "echo_sense", "insulated", "frostproof", "verdant", "overgrown",
           "moon_mend", "photosynthesis", "rooted", "kinetic", "stampede", "knockback",
           "aurora_mend", "stratus_glide"}
SKIP_PREFIX = ("set_",)
SKIP = {"unbreakable", "soulbound"}


# Silent Gear's own traits use effect types this scale doesn't model well, so they're priced from the hand-made table
# the balance uses (metal_difficulty.TRAIT_VALUE, "a stat a bit better" units), at 2 points per unit
SG_POINTS_PER_UNIT = 2  # the same rate metal_difficulty.trait_value uses the other way round


def material_power(traits, lst):
    """A part's traits added up at their levels (set bonuses and Unbreakable aside: they cost the part nothing)."""
    import metal_difficulty as md
    total = 0.0
    for t in lst:
        ns, name = t["trait"].split(":")
        lvl = t.get("level", 1)
        if name.startswith("set_") or name == "unbreakable":
            continue
        if ns == NS and name in traits:
            total += power(traits[name], lvl)
        else:
            total += md.TRAIT_VALUE.get(name, 1.0) * SG_POINTS_PER_UNIT * lvl
    return total


def materials_report(traits):
    """Each material's trait strength next to others of its stage: heads against heads, part materials by their
    strongest part against the same part, alloys against alloys. Flags what is far off for how hard it is to get."""
    sys.argv = [sys.argv[0]]
    import metal_difficulty as md
    import material_review as mr
    from traits import difficulty_stage
    alloys = {a["id"] for a in json.load(open(os.path.join(ROOT, "assets", NS, "alloys.json")))}
    from alloy_defs import BY_ID
    idx = json.load(open(os.path.join(HERE, "material_index.json")))
    rows = []
    for mid, mat in mr.materials().items():
        props = {k.split(":")[1]: v.get("traits", []) for k, v in (mat.get("properties") or {}).items() if isinstance(v, dict)}
        d = md.alloy_difficulty(BY_ID[mid]) if mid in BY_ID else md.difficulty(mid)
        if not d or not props:
            continue
        if "main" in props:
            part = "main"
        else:
            part = max(props, key=lambda p: material_power(traits, props[p]))
        kind = "alloy" if mid in alloys else part
        rows.append({"material": mid, "mod": "alloys" if mid in alloys else idx.get(mid, {}).get("mod", "?"),
                     "group": kind, "stage": difficulty_stage(d), "difficulty": d, "part": part,
                     "power": round(material_power(traits, props[part]), 1),
                     "traits": ", ".join(t["trait"].split(":")[1] + ("" if t.get("level", 1) == 1 else f" {t['level']}")
                                         for t in props[part])})
    groups = {}
    for r in rows:
        groups.setdefault((r["group"], r["stage"]), []).append(r["power"])
    for r in rows:
        g = groups[(r["group"], r["stage"])]
        r["median"] = statistics.median(g) if len(g) >= 4 else None
        r["ratio"] = r["power"] / r["median"] if r["median"] else None
    return rows


def main():
    traits = load_traits()
    if "--materials" in sys.argv:
        rows = materials_report(traits)
        for r in sorted(rows, key=lambda r: (r["ratio"] is None, -(r["ratio"] or 0))):
            if r["ratio"] is not None and (r["ratio"] > 2.5 or r["ratio"] < 0.33):
                flag = "HIGH" if r["ratio"] > 1 else "LOW "
                print(f"{flag} {r['material']:28} {r['mod']:22} {r['part']:9} difficulty {r['difficulty']:<5} "
                      f"{r['power']:6} (its group's middle {r['median']:.1f})  {r['traits']}")
        return
    rows = []
    for tid, t in traits.items():
        if tid in SKIP or tid.startswith(SKIP_PREFIX):
            continue
        rows.append((tid, round(typical(t), 2), t.get("max_level", 3), round(power(t, 1), 2)))
    rows.sort(key=lambda r: -r[1])
    med = statistics.median(r[1] for r in rows)
    out = [r for r in rows if r[1] > BAND[1] or (r[1] < BAND[0] and r[0] not in UTILITY)]
    if "--json" in sys.argv:
        json.dump({r[0]: {"at_level_2": r[1], "max_level": r[2], "level_1": r[3]} for r in rows},
                  open(sys.argv[sys.argv.index("--json") + 1], "w"), indent=1)
    if "--check" in sys.argv:
        for r in out:
            print(f"  FAIL {r[0]}: {r[1]} points at level 2, outside {BAND[0]} to {BAND[1]}")
        print(f"trait power: {len(rows)} traits, median {med:.1f} points at level 2, {len(out)} outside the band")
        sys.exit(1 if out else 0)
    print(f"{len(rows)} traits, median {med:.1f} points at level 2; band {BAND[0]} to {BAND[1]}")
    for tid, pl, mx, l1 in rows:
        mark = "  <<" if pl > BAND[1] else "  >>" if pl < BAND[0] and tid not in UTILITY else ""
        print(f"{pl:7.2f}  {tid:28} max {mx}  (level 1: {l1}){mark}")


if __name__ == "__main__":
    main()
