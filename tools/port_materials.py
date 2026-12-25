"""Ports Silent Gear materials from dragoni7's SilentCompat (MIT, 1.20.1 format) to Silent Gear 1.21.

Usage: python3 tools/port_materials.py <path to dragoni7 Silent-Compat checkout>

Only the materials listed in BATCH are ported. Their custom traits are mapped to Silent Gear's
built-in traits or to Silent Crossroads' own data traits; anything without a sensible match is dropped.
Ingredients always go through tags (ours use "required": false), so missing mods never break loading.
"""
import json
import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/ref/dragoni-compat"
OLD = os.path.join(SRC, "src/main/resources/data/silentcompat/silentgear_materials")
OLD_TAGS = os.path.join(SRC, "src/generated/resources/data/silentcompat/tags/items")
ROOT = os.path.join(os.path.dirname(__file__), "..", "src/main/resources")
NS = "silentcrossroads"

# material id -> (mod, ingredient). Ingredient: "#tag" or "item id" (wrapped in our own optional tag).
BATCH = {
    # Twilight Forest
    "alpha_yeti_fur": ("twilightforest", "twilightforest:alpha_yeti_fur"),
    "arctic_fur": ("twilightforest", "twilightforest:arctic_fur"),
    "naga_scale": ("twilightforest", "twilightforest:naga_scale"),
    "carminite": ("twilightforest", "#c:gems/carminite"),
    "fiery_ingot": ("twilightforest", "#c:ingots/fiery"),
    "ironwood_ingot": ("twilightforest", "#c:ingots/ironwood"),
    "knightly_ingot": ("twilightforest", "#c:ingots/knightmetal"),
    "steeleaf_ingot": ("twilightforest", "#c:ingots/steeleaf"),
    # Alex's Mobs
    "bear_fur": ("alexsmobs", "alexsmobs:bear_fur"),
    "bison_fur": ("alexsmobs", "alexsmobs:bison_fur_block"),
    "blood_sac": ("alexsmobs", "alexsmobs:blood_sac"),
    "centipede_leg": ("alexsmobs", "alexsmobs:centipede_leg"),
    "cockroach_wing": ("alexsmobs", "alexsmobs:cockroach_wing"),
    "crocodile": ("alexsmobs", "alexsmobs:crocodile_scute"),
    "dropbear_claw": ("alexsmobs", "alexsmobs:dropbear_claw"),
    "elastic_tendon": ("alexsmobs", "alexsmobs:elastic_tendon"),
    "emu_feather": ("alexsmobs", "alexsmobs:emu_feather"),
    "farseer_arm": ("alexsmobs", "alexsmobs:farseer_arm"),
    "fish_bones": ("alexsmobs", "alexsmobs:fish_bones"),
    "froststalker_horn": ("alexsmobs", "alexsmobs:froststalker_horn"),
    "gazelle_horn": ("alexsmobs", "alexsmobs:gazelle_horn"),
    "hemolymph_sac": ("alexsmobs", "alexsmobs:hemolymph_sac"),
    "komodo_spit": ("alexsmobs", "alexsmobs:komodo_spit"),
    "mimicream": ("alexsmobs", "alexsmobs:mimicream"),
    "moose_antler": ("alexsmobs", "alexsmobs:moose_antler"),
    "racoon_tail": ("alexsmobs", "alexsmobs:raccoon_tail"),
    "roadrunner_feather": ("alexsmobs", "alexsmobs:roadrunner_feather"),
    "rocky_shell": ("alexsmobs", "alexsmobs:rocky_shell"),
    "serpent_tooth": ("alexsmobs", "alexsmobs:bone_serpent_tooth"),
    "serrated_shark_tooth": ("alexsmobs", "alexsmobs:serrated_shark_tooth"),
    "shark_tooth": ("alexsmobs", "alexsmobs:shark_tooth"),
    "spiked_scute": ("alexsmobs", "alexsmobs:spiked_scute"),
    "straddlite": ("alexsmobs", "alexsmobs:straddlite"),
    "tarantula_hawk_wing": ("alexsmobs", "alexsmobs:tarantula_hawk_wing_fragment"),
    "lost_tentacle": ("alexsmobs", "alexsmobs:lost_tentacle"),
    "void_worm": ("alexsmobs", "alexsmobs:void_worm_mandible"),
    "whale_tooth": ("alexsmobs", "alexsmobs:cachalot_whale_tooth"),
    # Ars Nouveau
    "magebloom_fiber": ("ars_nouveau", "ars_nouveau:magebloom_fiber"),
    "source_gem": ("ars_nouveau", "#c:gems/source"),
    # L_Ender's Cataclysm
    "ignitium": ("cataclysm", "#c:ingots/ignitium"),
    "witherite": ("cataclysm", "#c:ingots/witherite"),
    "monsterous_horn": ("cataclysm", "cataclysm:monstrous_horn"),
    # Create
    "andesite_alloy": ("create", "create:andesite_alloy"),
    # Vanilla
    "chains": ("minecraft", "minecraft:chain"),
    "dried_kelp": ("minecraft", "minecraft:dried_kelp"),
    "ender_pearl": ("minecraft", "minecraft:ender_pearl"),
    "heart_of_the_sea": ("minecraft", "minecraft:heart_of_the_sea"),
    "magma_cream": ("minecraft", "minecraft:magma_cream"),
    "nautilus_shell": ("minecraft", "minecraft:nautilus_shell"),
    "nether_star": ("minecraft", "minecraft:nether_star"),
    "twisting_vines": ("minecraft", "minecraft:twisting_vines"),
    "weeping_vines": ("minecraft", "minecraft:weeping_vines"),
    "echo_shard": ("minecraft", "minecraft:echo_shard"),
    "rotten_flesh": ("minecraft", "minecraft:rotten_flesh"),
}

# Their custom traits -> Silent Gear built-ins or our own data traits (None = dropped)
TRAIT_MAP = {
    "silentcompat:cold": "silentgear:chilled",
    "silentcompat:yeti_strength": "silentgear:mighty",
    "silentcompat:feather_falling": "silentgear:flutter",
    "silentcompat:cushion": "silentgear:flutter",
    "silentcompat:naga_magic": "silentgear:flame_ward",
    "silentcompat:ironwood_magic": "silentgear:renew",
    "silentcompat:restoration": "silentgear:renew",
    "silentcompat:steeleaf_magic": "silentgear:fortunate",
    "silentcompat:bulwark": "silentgear:bastion",
    "silentcompat:dense": "silentgear:heavy",
    "silentcompat:nocturnal": "silentgear:kitty_vision",
    "silentcompat:mana_regen": NS + ":mana_regen",
    "silentcompat:mana_boost": NS + ":mana_boost",
    "silentcompat:spell_damage": NS + ":spell_damage",
    "silentcompat:fleet_footed": NS + ":swiftness",
    "silentcompat:swiftness": NS + ":swiftness",
    "silentcompat:swift_sneak": NS + ":swift_sneak",
    "silentcompat:knockback": NS + ":knockback",
    "silentcompat:fire_react": "silentgear:fiery",
    "silentcompat:withering": NS + ":withering",
    "silentcompat:weakening": NS + ":weakening",
    "silentcompat:thorns": NS + ":spiked",
}
MAX_LEVEL = {"silentgear:flame_ward": 1, "silentgear:kitty_vision": 1, "silentgear:fortunate": 3, "silentgear:ignite": 1,
             "silentgear:fiery": 2, NS + ":swift_sneak": 2, NS + ":spiked": 3}


def attribute_trait(attr, values, op="add_value", key="all/any", conditions=None):
    return {"conditions": conditions or [],
            "effects": [{"type": "silentgear:attribute",
                         "attribute_modifiers": {key: [{"attribute": attr, "operation": op, "values": values}]}}],
            "max_level": len(values)}


def target_effect_trait(effect, seconds_per_level, levels=3):
    by_level = {str(i): [{"duration": 20 * seconds_per_level * i, "id": effect, "show_icon": True}] for i in range(1, levels + 1)}
    return {"conditions": [{"type": "silentgear:gear_type", "gear_type": "silentgear:tool"}],
            "effects": [{"type": "silentgear:target_effect", "effects_by_level": {"silentgear:tool": by_level}}],
            "max_level": levels}


ARMOR = [{"type": "silentgear:or", "values": [{"type": "silentgear:gear_type", "gear_type": "silentgear:armor"},
                                               {"type": "silentgear:gear_type", "gear_type": "silentgear:curio"}]}]

def t_mod(definition):
    """The mod whose attribute a trait uses, if it isn't vanilla."""
    import re
    found = re.findall(r'"attribute": "([a-z0-9_]+):', json.dumps(definition))
    mods = {m for m in found if m != "minecraft"}
    return mods.pop() if mods else None


# Our own data-only traits: id -> (definition, English name, English description)
TRAITS = {
    "mana_regen": (attribute_trait("ars_nouveau:ars_nouveau.perk.mana_regen", [1.0, 2.0, 3.0, 4.0, 5.0]),
                   "Mana Regen", "More mana regeneration (Ars Nouveau)"),
    "mana_boost": (attribute_trait("ars_nouveau:ars_nouveau.perk.max_mana", [10.0, 20.0, 30.0, 40.0, 50.0]),
                   "Mana Boost", "More maximum mana (Ars Nouveau)"),
    "spell_damage": (attribute_trait("ars_nouveau:ars_nouveau.perk.spell_damage", [1.0, 2.0, 3.0, 4.0, 5.0]),
                     "Spell Damage", "Spells deal more damage (Ars Nouveau)"),
    "swiftness": (attribute_trait("minecraft:generic.movement_speed", [0.02, 0.04, 0.06, 0.08, 0.1], op="add_multiplied_base"),
                  "Swiftness", "Move a little faster"),
    "knockback": (attribute_trait("minecraft:generic.attack_knockback", [0.25, 0.5, 0.75, 1.0, 1.25],
                                  conditions=[{"type": "silentgear:gear_type", "gear_type": "silentgear:weapon"}]),
                  "Knockback", "Attacks knock enemies further back"),
    "swift_sneak": ({"conditions": ARMOR, "effects": [{"type": "silentgear:enchantment", "enchantments": {"minecraft:swift_sneak": [1, 2]}}],
                     "max_level": 2}, "Swift Sneak", "Move faster while sneaking"),
    "withering": (target_effect_trait("minecraft:wither", 2), "Withering", "Hits inflict Wither"),
    "weakening": (target_effect_trait("minecraft:weakness", 3), "Weakening", "Hits inflict Weakness"),
}

# Rebalance against Silent Gear 1.21's own materials (iron 15 armor, diamond 20/8, crimson steel 22/10).
# Their values were tuned for Silent Gear 1.20; these pull the outliers back in line.
BALANCE = {
    # Metals and gems, put on the same ladder as tools/add_metals.py (see LADDER there)
    "fiery_ingot": {"durability": 2000.0, "attack_damage": 6.0, "harvest_speed": 13.0, "armor": 22.0,
                    "armor_toughness": 8.0},    # Twilight's fiery is netherite-level
    "knightly_ingot": {"durability": 1100.0, "attack_damage": 3.5, "harvest_speed": 8.0, "armor": 20.0,
                       "armor_toughness": 6.0},  # knightmetal is diamond-level
    "steeleaf_ingot": {"durability": 900.0, "attack_damage": 3.0, "harvest_speed": 9.0, "armor": 19.0,
                       "armor_toughness": 4.0},  # was 131 durability with a diamond tier
    "ironwood_ingot": {"durability": 400.0, "attack_damage": 2.5, "harvest_speed": 6.5, "armor": 16.0,
                       "armor_toughness": 1.0},
    "carminite": {"durability": 350.0, "attack_damage": 2.5, "armor": 14.0, "armor_toughness": 0.5},
    "source_gem": {"durability": 300.0, "armor": 14.0},
    "andesite_alloy": {"durability": 180.0, "attack_damage": 1.2, "harvest_speed": 5.0, "armor": 10.0},
    "naga_scale": {"armor": 18.0},              # was 24: Twilight naga armor sits between iron and diamond
    "alpha_yeti_fur": {"armor_toughness": 8.0},  # was 12: more than diamond
    "centipede_leg": {"armor": 14.0},           # was 20 for a mob drop
    "crocodile": {"armor": 16.0},               # was 20
    "moose_antler": {"armor": 12.0},            # was 18
    "spiked_scute": {"armor": 15.0},            # was 17
}

# Metals that melt in the Foundry (see tools/gen_molten.py). With Silent Gear Metalworks installed, the
# "casting" category makes their parts cast-only, like Silent Gear's own metals; without it, it does nothing.
CASTING = {"fiery_ingot", "ironwood_ingot", "knightly_ingot", "steeleaf_ingot", "ignitium", "witherite"}


# parts these materials make beyond the old compat data (0.38 part pass): stats here, traits in trait_sets.py
EXTRA_PARTS = {'dried_kelp': {'binding': {'repair_efficiency': {'operation': 'MULTIPLY_BASE', 'value': 0.05}, 'traits': []}, 'cord': {'draw_speed': {'operation': 'MULTIPLY_BASE', 'value': 0.15}}}, 'racoon_tail': {'grip': {'attack_speed': {'operation': 'ADD', 'value': 0.15}, 'harvest_speed': {'operation': 'MULTIPLY_BASE', 'value': 0.1}, 'repair_efficiency': {'operation': 'MULTIPLY_BASE', 'value': 0.1}, 'traits': []}, 'lining': {'traits': []}}, 'twisting_vines': {'cord': {'draw_speed': {'operation': 'MULTIPLY_BASE', 'value': 0.15}}}, 'weeping_vines': {'cord': {'draw_speed': {'operation': 'MULTIPLY_BASE', 'value': 0.15}}}, 'bison_fur': {'lining': {'traits': []}}}

PART_MAP = {"adornment": "setting"}
STAT_MAP = {"melee_damage": "attack_damage", "ranged_speed": "draw_speed"}
OP_MAP = {"add": "ADD", "mul1": "MULTIPLY_BASE", "mul2": "MULTIPLY_TOTAL", "avg": "AVERAGE", "max": "MAX"}
TIERS = {
    "minecraft:wood": ("wood", "0", "minecraft:incorrect_for_wooden_tool"),
    "minecraft:stone": ("stone", "1", "minecraft:incorrect_for_stone_tool"),
    "minecraft:gold": ("gold", "0", "minecraft:incorrect_for_gold_tool"),
    "minecraft:iron": ("iron", "2", "minecraft:incorrect_for_iron_tool"),
    "minecraft:diamond": ("diamond", "3", "minecraft:incorrect_for_diamond_tool"),
    "minecraft:netherite": ("netherite", "4", "minecraft:incorrect_for_netherite_tool"),
}
# Twilight Forest's own tiers (its tags point at the vanilla ones, so they rank the same)
TIERS.update({
    "twilightforest:ironwood": ("ironwood", "2", "twilightforest:incorrect_for_ironwood_tool"),
    "twilightforest:steeleaf": ("steeleaf", "3", "twilightforest:incorrect_for_steeleaf_tool"),
    "twilightforest:knightmetal": ("knightmetal", "3", "twilightforest:incorrect_for_knightmetal_tool"),
    "twilightforest:fiery": ("fiery", "4", "twilightforest:incorrect_for_fiery_tool"),
})
# Our tier where it differs from SilentCompat's (or SilentCompat had none for the part)
TIER_OVERRIDE = {
    "ironwood_ingot": "twilightforest:ironwood",
    "steeleaf_ingot": "twilightforest:steeleaf",
    "knightly_ingot": "twilightforest:knightmetal",
    "fiery_ingot": "twilightforest:fiery",
}
TIER_CATEGORY = {0: "basic", 1: "basic", 2: "intermediate", 3: "advanced", 4: "endgame", 5: "endgame"}

report = []


def stat_value(v):
    # Old SilentCompat files use {"add": x} or a list of such maps; Silent Gear 4.2 wants
    # {"operation": ..., "value": ...} (or a list of those)
    if isinstance(v, list):
        return [stat_value(x) for x in v]
    if isinstance(v, dict) and "operation" not in v:
        (op, val), = v.items()
        return {"operation": OP_MAP[op], "value": float(val)}
    return v


def condition(c):
    c = dict(c)
    if c.get("type") == "silentgear:gear_type" and ":" not in c.get("gear_type", ":"):
        c["gear_type"] = "silentgear:" + c["gear_type"]
    if "values" in c:
        c["values"] = [condition(x) for x in c["values"]]
    if "value" in c and isinstance(c["value"], dict):
        c["value"] = condition(c["value"])
    return c


def trait(t, mid):
    name = t["name"]
    if name.startswith("silentcompat:"):
        new = TRAIT_MAP.get(name)
        if new is None:
            report.append(f"{mid}: dropped {name}")
            return None
        name = new
    level = int(t.get("level", 1))
    level = min(level, MAX_LEVEL.get(name, level))
    return {"conditions": [condition(c) for c in t.get("conditions", [])], "level": level, "trait": name}


# the mod's item has changed colour since the old compat data was written: match its current texture
RECOLOR = {"source_gem": "#FFA860D8"}


def color(d):
    for layers in d.get("model", {}).values():
        for layer in layers:
            if "color" in layer:
                return "#FF" + layer["color"].lstrip("#").upper()[-6:]
    return "#FFFFFFFF"


def texture_type(d):
    for layer in d.get("model", {}).get("main/all", []):
        if layer.get("texture", "").endswith("_lc"):
            return "LOW_CONTRAST"
    return "HIGH_CONTRAST"


def convert(mid, mod, ingredient, lang, tags):
    d = json.load(open(os.path.join(OLD, mid + ".json")))
    avail = d.get("availability", {})
    cats = list(avail.get("categories", []))
    tier_cat = TIER_CATEGORY.get(int(avail.get("tier", 1)))
    if tier_cat and tier_cat not in cats:
        cats.append(tier_cat)
    if mid in CASTING:
        cats.append("casting")

    if ingredient.startswith("#"):
        ing = {"tag": ingredient[1:]}
    else:
        tag = f"{NS}:materials/{mid}"
        tags[mid] = ingredient
        ing = {"tag": tag}

    props = {}
    parts = set(d.get("stats", {})) | set(d.get("traits", {}))
    for part in sorted(parts):
        out = {}
        for k, v in d.get("stats", {}).get(part, {}).items():
            out[STAT_MAP.get(k, k)] = stat_value(v)
        traits = []
        for t in (trait(x, mid) for x in d.get("traits", {}).get(part, [])):
            if not t:
                continue
            same = next((x for x in traits if x["trait"] == t["trait"]), None)
            if same:  # two old traits mapped to the same new one: keep the stronger
                same["level"] = max(same["level"], t["level"])
            else:
                traits.append(t)
        if traits:
            out["traits"] = traits
        tier = TIER_OVERRIDE.get(mid, d.get("harvest_tier"))
        # Like Silent Gear, only metal and gem tips and coatings raise a tool's tier
        tier_part = part == "main" or (part in ("tip", "coating") and ("metal" in cats or "gem" in cats))
        if tier_part and tier in TIERS:
            name, hint, tag = TIERS[tier]
            out["harvest_tier"] = {"incorrect_blocks_for_tool": tag, "level_hint": hint, "name": name}
        if part == "main" and mid in BALANCE:
            for key, value in BALANCE[mid].items():
                old = out.get(key)
                out[key] = value
                if key == "armor" and isinstance(old, (int, float)) and old > 0:
                    # Keep the per-piece armor in proportion
                    for piece in ("armor/helmet", "armor/chestplate", "armor/leggings", "armor/boots"):
                        if isinstance(out.get(piece), (int, float)):
                            out[piece] = round(out[piece] * value / old)
                report.append(f"{mid}: {key} {old} -> {value}")
        if out:
            props["silentgear:" + PART_MAP.get(part, part)] = out

    for part, extra_props in EXTRA_PARTS.get(mid, {}).items():
        props.setdefault("silentgear:" + part, json.loads(json.dumps(extra_props)))

    display_name = d.get("name", {}).get("text") or mid.replace("_", " ").title()
    lang[f"material.{NS}.{mid}"] = display_name[:1].upper() + display_name[1:]

    return {
        "type": "silentgear:simple",
        "parent": "silentgear:empty",
        "crafting": {
            "can_salvage": avail.get("can_salvage", True),
            "categories": cats,
            "gear_type_blacklist": [],
            "ingredient": ing,
            "part_substitutes": {},
        },
        "display": {
            "color": RECOLOR.get(mid, color(d)),
            "main_texture_type": texture_type(d),
            "name": {"translate": f"material.{NS}.{mid}"},
            "name_prefix": "",
        },
        "properties": props,
    }


def write(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def main():
    lang, tags = {}, {}
    for mid, (mod, ingredient) in BATCH.items():
        mat = convert(mid, mod, ingredient, lang, tags)
        write(os.path.join(ROOT, f"data/{NS}/silentgear_materials/{mid}.json"), mat)
    for mid, item in tags.items():
        write(os.path.join(ROOT, f"data/{NS}/tags/item/materials/{mid}.json"),
              {"replace": False, "values": [{"id": item, "required": False}]})

    for tid, (definition, name, desc) in TRAITS.items():
        t = dict(definition)
        t["name"] = {"translate": f"trait.{NS}.{tid}"}
        t["description"] = {"translate": f"trait.{NS}.{tid}.desc"}
        # Traits that use another mod's attributes ship in a pack that is only added when that mod is
        # installed (see CompatPacks.java); Silent Gear can't skip a trait whose attribute is missing.
        mod = t_mod(definition)
        base = f"compat/{mod}/" if mod else ""
        write(os.path.join(ROOT, f"{base}data/{NS}/silentgear_traits/{tid}.json"), dict(sorted(t.items())))
        lang[f"trait.{NS}.{tid}"] = name
        lang[f"trait.{NS}.{tid}.desc"] = desc

    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    existing = json.load(open(lang_path))
    existing.update(dict(sorted(lang.items())))
    write(lang_path, existing)
    print(f"ported {len(BATCH)} materials, {len(tags)} tags")
    print("\n".join(report))


main()
