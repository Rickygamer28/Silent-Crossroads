"""Silent Crossroads' own traits: one definition per trait, which materials get it, and the doc table rows.

Run after port_materials.py, add_metals.py and parts.py: it writes the trait files, adds the traits to the
generated material files, writes the entity tags the traits use, and prints the doc tables (--doc).

Traits that use another mod's effects or attributes go in compat/<modid>/ so they only load with that mod
(CompatPacks.java). PLANNED lists the ideas that need the other mod's code and aren't built yet.
"""
import glob
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
NS = "silentcrossroads"
MATS = os.path.join(ROOT, f"data/{NS}/silentgear_materials")


# ---------------------------------------------------------------- effect builders (Silent Gear's own types)
def attr(attribute, values, op="add_value", key="all/any"):
    return {"type": "silentgear:attribute",
            "attribute_modifiers": {key: [{"attribute": attribute, "operation": op, "values": values}]}}


def wielder(effect, levels, gear="silentgear:armor", kind="trait_level"):
    entry = [{"type": kind, "duration": 38, "effect": effect, "levels": levels}]
    effects = {gear: entry}
    if gear == "silentgear:armor" and kind == "trait_level":
        effects["silentgear:curio"] = entry  # rings and bracelets too (Silent Gear keys jewelry as curio)
    return {"type": "silentgear:wielder_effect", "potion_effects": effects}


def target(effect, seconds, amplifier=0, gear="silentgear:all", max_level=3):
    return {"type": "silentgear:target_effect", "effects_by_level": {gear: {
        str(lvl): [{"id": effect, "duration": int(seconds * lvl * 20), "amplifier": amplifier,
                    "show_icon": True}] for lvl in range(1, max_level + 1)}}}


def cancel(*effects):
    return {"type": "silentgear:cancel_effects", "cleared_effects": list(effects)}


def negate(damage_tag, scale):
    return {"type": "silentgear:negate_damage", "damage_type_tag": damage_tag, "negated_damage_scale": scale}


def durability(chance, scale=-1):
    return {"type": "silentgear:durability", "activation_chance": chance, "effect_scale": scale}


def mining(block_tag, modifier):
    return {"type": "silentgear:block_mining_speed", "block_tag": block_tag, "speed_modifier": modifier}


def enchant(enchantment, levels):
    return {"type": "silentgear:enchantment", "enchantments": {enchantment: levels}}


def magnet(strength, range_):
    return {"type": "silentgear:item_magnet", "pull_strength": strength, "effect_range": range_}


def fireproof():
    return {"type": "silentgear:fireproof"}


# ---------------------------------------------------------------- our effect types (trait package in Java)
def cond(kind, block_tag=None):
    c = {"kind": kind}
    if block_tag:
        c["block_tag"] = block_tag
    return c


def cdmg(bonus, kind="always", target_tag=None, in_water=False, per_armor=False, max_bonus=None, block_tag=None):
    e = {"type": f"{NS}:conditional_damage", "bonus_per_level": bonus, "condition": cond(kind, block_tag)}
    if target_tag:
        e["target_tag"] = target_tag
    if in_water:
        e["target_in_water"] = True
    if per_armor:
        e["per_armor_point"] = True
    if max_bonus is not None:
        e["max_bonus"] = max_bonus
    return e


def crepair(seconds, kind, block_tag=None, amount=1):
    return {"type": f"{NS}:conditional_repair", "interval_ticks": int(seconds * 20), "amount": amount,
            "condition": cond(kind, block_tag)}


def ceffect(effect, kind="always", amplifier=0, scale=False, block_tag=None):
    return {"type": f"{NS}:conditional_wielder_effect", "effect": effect, "amplifier": amplifier,
            "scale_amplifier": scale, "condition": cond(kind, block_tag)}


def reduce(per_level=0.0, dodge=0.0, attacker_tag=None, projectiles=False, melee=False):
    e = {"type": f"{NS}:damage_reduction", "reduction_per_level": per_level, "dodge_chance_per_level": dodge}
    if attacker_tag:
        e["attacker_tag"] = attacker_tag
    if projectiles:
        e["projectiles_only"] = True
    if melee:
        e["melee_only"] = True
    return e


def onhit(kind, value, when="always"):
    return {"type": f"{NS}:on_hit", "kind": kind, "value_per_level": value, "condition": cond(when)}


def second_wind(cooldown):
    return {"type": f"{NS}:second_wind", "cooldown_seconds": cooldown}


def reveal(range_per_level, kind="always"):
    return {"type": f"{NS}:reveal", "range_per_level": range_per_level, "condition": cond(kind)}


def hook(name, value=None, amount=None, cost=None, interval=None, effect=None, ids=None):
    """Our mod_hook effect type (ModHookEffect.java); the hook decides what the numbers mean."""
    e = {"type": f"{NS}:mod_hook", "hook": name}
    for k, v in (("value_per_level", value), ("amount", amount), ("cost", cost), ("interval_seconds", interval),
                 ("effect", effect), ("ids", ids)):
        if v is not None:
            e[k] = v
    return e


def energy(capacity, per_durability=0, recharge=None):
    return hook("energy_storage", value=capacity, cost=per_durability, amount=recharge)


def property_mod(prop, multiplier):
    return {"type": "silentgear:number_property_modifier", "property_modifiers": {prop: {
        "base_multiplier": multiplier, "multiply_damage_ratio": False, "multiply_original_value": True}}}


ARMOR = [{"type": "silentgear:gear_type", "gear_type": "silentgear:armor"}]
TOOL = [{"type": "silentgear:gear_type", "gear_type": "silentgear:tool"}]
HARVEST = [{"type": "silentgear:gear_type", "gear_type": "silentgear:harvest_tool"}]


# ---------------------------------------------------------------- entity tags the traits aim at
def e(*ids):
    return list(ids)


ENTITY_TAGS = {
    "ice_creatures": e("iceandfire:ice_dragon", "minecraft:stray", "twilightforest:alpha_yeti", "twilightforest:yeti",
                       "twilightforest:snow_queen", "minecraft:snow_golem"),
    "fire_creatures": e("iceandfire:fire_dragon", "minecraft:blaze", "minecraft:magma_cube", "cataclysm:ignis"),
    "dragons": e("iceandfire:fire_dragon", "iceandfire:ice_dragon", "iceandfire:lightning_dragon",
                 "minecraft:ender_dragon"),
    "crimson_cult": e(*[f"thaumaturge:{x}" for x in ("cultist_cleric", "cultist_knight", "cultist_leader",
                                                      "cultist_ranger", "cultist_ranger_captain", "eldritch_crab",
                                                      "eldritch_golem", "eldritch_guardian", "eldritch_warden")]),
    "taint": e(*[f"thaumaturge:{x}" for x in ("taint_crawler", "taint_seed", "taint_seed_prime", "taint_swarm",
                                               "taintacle", "taintacle_giant", "taintacle_small")]),
    "fire_dragons": e("iceandfire:fire_dragon"),
    "ice_dragons": e("iceandfire:ice_dragon"),
    "lightning_dragons": e("iceandfire:lightning_dragon"),
    "lich": e("twilightforest:lich", "twilightforest:lich_minion"),
    "hydra": e("twilightforest:hydra"),
    "snow_queen": e("twilightforest:snow_queen", "twilightforest:snow_guardian"),
    "gaze_mobs": e("iceandfire:gorgon", "iceandfire:cockatrice"),
    "undergarden_mobs": e(*(f"undergarden:{m}" for m in (
        "rotling", "rotwalker", "rotbeast", "rotbelcher", "brute", "nargoyle", "muncher", "sploogie", "gwib",
        "stoneborn", "scintling", "denizen", "forgotten", "forgotten_guardian"))),
    "forgotten_guardian": e("undergarden:forgotten_guardian", "undergarden:forgotten"),
    "aether_bosses": e("aether:slider", "aether:valkyrie_queen", "aether:sun_spirit", "aether:valkyrie"),
    "gaia_guardian": e("botania:doppleganger"),
    "wardens": e("minecraft:warden", "deeperdarker:stalker"),
    "sculk_mobs": e("minecraft:warden", "deeperdarker:stalker", "deeperdarker:sculk_snapper",
                    "deeperdarker:sculk_centipede", "deeperdarker:sculk_leech", "deeperdarker:shattered",
                    "deeperdarker:shriek_worm", "deeperdarker:angler_fish"),
    "ignis": e("cataclysm:ignis"),
    "harbinger": e("cataclysm:the_harbinger"),
    "ancient_remnant": e("cataclysm:ancient_remnant", "cataclysm:modern_remnant"),
    "maledictus": e("cataclysm:maledictus"),
    "ender_guardian": e("cataclysm:ender_guardian"),
    "netherite_monstrosity": e("cataclysm:netherite_monstrosity"),
    "cataclysm_undead": e("cataclysm:koboleton", "cataclysm:maledictus"),
    "knight_phantoms": e("twilightforest:knight_phantom"),
    "ghasts": e("minecraft:ghast", "twilightforest:ur_ghast", "twilightforest:carminite_ghastguard",
                "twilightforest:carminite_ghastling"),
    "vengeance_spirits": e("evilcraft:vengeance_spirit"),
    "void_worm": e("alexsmobs:void_worm"),
    "piglich": e("allthemodium:piglich"),
    "chaos_guardian": e("draconicevolution:draconic_guardian", "draconicevolution:guardian_wither"),
    "end_mobs": e("minecraft:enderman", "minecraft:endermite", "minecraft:shulker", "minecraft:ender_dragon",
                  "cataclysm:ender_guardian", "alexsmobs:void_worm"),
    "nether_mobs": e("minecraft:blaze", "minecraft:ghast", "minecraft:magma_cube", "minecraft:piglin",
                     "minecraft:piglin_brute", "minecraft:hoglin", "minecraft:zoglin", "minecraft:wither_skeleton",
                     "minecraft:zombified_piglin", "minecraft:strider"),
    "fire_immune": e("minecraft:blaze", "minecraft:ghast", "minecraft:magma_cube", "minecraft:strider",
                     "minecraft:wither_skeleton", "minecraft:zombified_piglin", "cataclysm:ignis"),
}
for k in ENTITY_TAGS:
    ENTITY_TAGS[k] = ENTITY_TAGS[k]
# Damage type tags: each dragon's breath plus the vanilla damage of its element
DAMAGE_TAGS = {
    "dragon_fire": ["iceandfire:dragon_fire", "#minecraft:is_fire"],
    "dragon_ice": ["iceandfire:dragon_ice", "#minecraft:is_freezing"],
    "dragon_lightning": ["iceandfire:dragon_lightning", "#minecraft:is_lightning"],
    "gorgon": ["iceandfire:gorgon"],
}
T_ = lambda name: f"{NS}:{name}"  # noqa: E731


# ---------------------------------------------------------------- the traits
TRAITS = {}


def trait(tid, name, desc, effects, max_level=3, mod=None, conditions=None):
    if tid in TRAITS:
        raise SystemExit(f"trait {tid} is defined twice")
    TRAITS[tid] = dict(name=name, desc=desc, effects=effects, max_level=max_level, mod=mod,
                       conditions=conditions or [])


# Magic mods
trait("source_attuned", "Source Attuned", "More maximum mana and mana regeneration",
      [attr("ars_nouveau:ars_nouveau.perk.max_mana", [10.0, 20.0, 30.0]),
       attr("ars_nouveau:ars_nouveau.perk.mana_regen", [1.0, 2.0, 3.0])], mod="ars_nouveau")
trait("mana_weave", "Mana Weave", "More mana regeneration while worn",
      [attr("ars_nouveau:ars_nouveau.perk.mana_regen", [1.0, 2.0, 3.0])], mod="ars_nouveau")
trait("spirit_reaper", "Spirit Reaper", "Mobs drop more Malum spirits (Spirit Spoils)",
      [attr("malum:spirit_spoils", [1.0, 2.0, 3.0])], mod="malum")
trait("soul_ward_halo", "Soul Ward Halo", "More Malum Soul Ward capacity",
      [attr("malum:soul_ward_capacity", [2.0, 4.0, 6.0])], mod="malum")
trait("malignant_conversion", "Malignant Conversion", "Malum's Malignant Conversion, like malignant armor",
      [attr("malum:malignant_conversion", [0.05, 0.1, 0.15])], mod="malum")
trait("earthen_resonance", "Earthen Resonance", "More Malum Arcane Resonance",
      [attr("malum:arcane_resonance", [0.05, 0.1, 0.15], op="add_multiplied_base")], mod="malum")
trait("soul_weave", "Soul Weave", "Malum Soul Ward recovers faster",
      [attr("malum:soul_ward_recovery_rate", [0.1, 0.2, 0.3], op="add_multiplied_base")], mod="malum")
trait("unyielding", "Unyielding", "Less explosion damage",
      [negate("minecraft:is_explosion", 0.15)], conditions=ARMOR)
trait("dragonhide", "Dragonhide", "Less fire and explosion damage",
      [negate("minecraft:is_fire", 0.05), negate("minecraft:is_explosion", 0.05)], conditions=ARMOR)
trait("ordo_seal", "Ordo Seal", "Immune to Thaumaturge's Flux Taint and Vis Exhaust",
      [cancel("thaumaturge:flux_taint", "thaumaturge:vis_exhaust")], mod="thaumaturge")
trait("tainted", "Tainted", "Hits give the target Thaumaturge's Flux Taint",
      [target("thaumaturge:flux_taint", 2)], mod="thaumaturge", conditions=TOOL)
trait("vis_weave", "Vis Weave", "Wands and foci cost less vis (Thaumaturge vis discount)",
      [attr("thaumaturge:vis_discount", [0.03, 0.06, 0.09], key="armor/armor")], mod="thaumaturge")
trait("adamant_will", "Adamant Will", "Immune to Weakness and Mining Fatigue; Thaumaturge's Warp Ward",
      [cancel("minecraft:weakness", "minecraft:mining_fatigue"), ceffect("thaumaturge:warp_ward")],
      mod="thaumaturge")
trait("primal_surge", "Primal Surge", "More damage", [cdmg(0.07)], conditions=TOOL)
trait("frostproof", "Frostproof", "Immune to freezing", [negate("minecraft:is_freezing", 0.34)])
# banes work both ways, like the boss banes: more damage to their group with tools, less damage from it on armor
trait("undead_bane", "Undead Bane", "More damage to undead; less damage from them",
      [cdmg(0.2, target_tag="minecraft:undead"), reduce(0.05, attacker_tag="minecraft:undead")])
trait("verdant", "Verdant", "Repairs near leaves", [crepair(15, "near_block", "minecraft:leaves")])
trait("crimson_rite", "Crimson Rite", "More damage to crimson cultists and eldritch mobs; less damage from them",
      [cdmg(0.2, target_tag=T_("crimson_cult")), reduce(0.05, attacker_tag=T_("crimson_cult"))])
trait("lucid", "Lucid", "Immune to Darkness and Blindness; night vision on helmets",
      [cancel("minecraft:darkness", "minecraft:blindness"), wielder("minecraft:night_vision", [1], "silentgear:helmet")])
trait("aer_cap", "Aer Cap", "Faster movement and less fall damage",
      [attr("minecraft:generic.movement_speed", [0.05, 0.1, 0.15], op="add_multiplied_base"),
       negate("minecraft:is_fall", 0.1)])
trait("disjunction", "Disjunction", "Immune to poison, hunger and nausea",
      [cancel("minecraft:poison", "minecraft:hunger", "minecraft:nausea")])
trait("tainted_coils", "Tainted Coils", "Knockback resistance; immune to Flux Taint",
      [attr("minecraft:generic.knockback_resistance", [0.1, 0.2, 0.3], key="armor/armor"),
       cancel("thaumaturge:flux_taint")], mod="thaumaturge")
trait("otherworld_sight", "Otherworld Sight", "Occultism's Third Eye while held: see otherworld ores",
      [ceffect("occultism:third_eye")], mod="occultism")
trait("chant_ward", "Chant Ward", "Less magic damage", [negate("minecraft:witch_resistant_to", 0.1)],
      conditions=ARMOR)
trait("shade", "Shade", "Invisible while sneaking", [ceffect("minecraft:invisibility", "sneaking")])
trait("starlit", "Starlit", "Haste at night under the open sky", [ceffect("minecraft:haste", "open_sky_night", scale=True)])
trait("starlight_lens", "Starlight Lens", "Haste in daylight under the open sky", [ceffect("minecraft:haste", "sunlight")])
trait("lunar", "Lunar", "Stronger the fuller the moon; regeneration at full moon",
      [cdmg(0.1, "moonlight"), ceffect("minecraft:regeneration", "full_moon")])
trait("overgrown", "Overgrown", "Repairs in sunlight", [crepair(30, "sunlight")])
trait("vengeance_bane", "Vengeance Bane", "More damage to EvilCraft's vengeance spirits; less damage from them",
      [cdmg(0.3, target_tag=T_("vengeance_spirits")), reduce(0.05, attacker_tag=T_("vengeance_spirits"))])
trait("lunar_fury", "Lunar Fury", "Much more damage at full moon, a little more on other nights",
      [cdmg(0.2, "full_moon"), cdmg(0.03, "night")])
trait("gilded", "Gilded", "A little luck", [attr("minecraft:generic.luck", [0.5, 1.0, 1.5])])
trait("onyx_guard", "Onyx Guard", "More armor toughness",
      [attr("minecraft:generic.armor_toughness", [0.5, 1.0, 1.5], key="armor/armor")])
trait("weightless", "Weightless", "Pastel's Lightweight effect while worn", [ceffect("pastel:lightweight")], mod="pastel")
trait("gravity_well", "Gravity Well", "Pastel's Density effect while worn: heavier, harder to knock back",
      [ceffect("pastel:density")], mod="pastel")

# Tech mods
trait("conductive", "Conductive", "Faster mining on stone",
      [mining("minecraft:base_stone_overworld", 0.1)], conditions=HARVEST)
trait("stormborn", "Stormborn", "More damage while it rains", [cdmg(0.1, "raining")])
trait("foresight", "Foresight", "Chance to dodge a melee hit", [reduce(dodge=0.025, melee=True)], conditions=ARMOR)
trait("chaos_splinter", "Chaos Splinter", "Less damage from the Chaos Guardian; more damage to it",
      [reduce(0.05, attacker_tag=T_("chaos_guardian")), cdmg(0.2, target_tag=T_("chaos_guardian"))])
trait("chaotic_overload", "Chaotic Overload", "More damage; costs extra durability",
      [cdmg(0.1), durability(0.2, 1)], conditions=TOOL)
trait("thermocouple", "Thermocouple", "Haste in the Nether; immune to freezing",
      [ceffect("minecraft:haste", "in_nether"), negate("minecraft:is_freezing", 0.34)])
trait("insulated", "Insulated", "Less lightning damage", [negate("minecraft:is_lightning", 0.34)])
trait("hardy", "Hardy", "Chance to not use durability", [durability(0.05)])
trait("polished", "Polished", "Chance to not use durability", [durability(0.1)])
trait("budding_growth", "Budding Growth", "Chance of extra gem drops when mining",
      [{"type": "silentgear:bonus_drops", "base_chance": 0.5, "bonus_multiplier": 1.0,
        "ingredient": {"tag": "c:gems"}, "matched_items_text_for_wiki": "gems"}], conditions=HARVEST)
trait("crippling", "Crippling", "Hits slow the target", [target("minecraft:slowness", 1, amplifier=1)],
      conditions=TOOL)
trait("dark_edge", "Dark Edge", "More damage to Nether mobs; less damage from them", [cdmg(0.1, target_tag=T_("nether_mobs")), reduce(0.05, attacker_tag=T_("nether_mobs"))])
trait("restonia", "Restonia", "Haste while held", [ceffect("minecraft:haste")], conditions=TOOL)
trait("void_edge", "Void Edge", "More damage in darkness", [cdmg(0.1, "dark")])
trait("plunderer", "Plunderer", "Looting on weapons", [enchant("minecraft:looting", [1, 2, 3])])
trait("wicked", "Wicked", "More damage at night; withers targets", [cdmg(0.12, "night"), target("minecraft:wither", 2)],
      conditions=TOOL)
trait("chainmail", "Chainmail", "Less damage from arrows and melee hits, like a mail shirt under plate",
      [reduce(0.03, projectiles=True), reduce(0.02, melee=True)], conditions=ARMOR)
trait("temporal_guard", "Temporal Guard", "Less damage from projectiles", [reduce(0.025, projectiles=True)],
      conditions=ARMOR)
trait("artron_spark", "Artron Spark", "Faster attacks", [attr("minecraft:generic.attack_speed", [0.07, 0.14, 0.21], op="add_multiplied_base")])
trait("collapsing_star", "Collapsing Star", "Hits pull nearby mobs toward you", [onhit("gravity_well", 0.3)],
      conditions=TOOL)
trait("ferric_pull", "Ferric Pull", "Pulls nearby items to you", [magnet(0.04, 4.0)])
trait("sky_walker", "Sky Walker", "Slow falling while sneaking", [ceffect("minecraft:slow_falling", "sneaking")])
trait("eclipse", "Eclipse", "Night vision on helmets; more damage at night",
      [wielder("minecraft:night_vision", [1], "silentgear:helmet"), cdmg(0.1, "night")])
trait("prosperous", "Prosperous", "Fortune on tools", [enchant("minecraft:fortune", [1, 2, 3])], conditions=HARVEST)
trait("hazmat_grip", "Hazmat Grip", "Immune to poison", [cancel("minecraft:poison")])

# Adventure and boss mods
trait("dragonfire", "Dragonfire", "More damage to ice dragons and other ice creatures; less damage from them", [cdmg(0.2, target_tag=T_("ice_creatures")), reduce(0.05, attacker_tag=T_("ice_creatures"))])
trait("frostbite", "Frostbite", "Hits freeze the target in place; more damage to fire creatures",
      [target("iceandfire:frozen", 1), cdmg(0.2, target_tag=T_("fire_creatures"))], mod="iceandfire")
trait("stormcaller", "Stormcaller", "More damage while it storms; immune to lightning",
      [cdmg(0.2, "storming"), negate("minecraft:is_lightning", 0.34)])
trait("phasing", "Phasing", "More damage against armored targets",
      [cdmg(0.01, per_armor=True, max_bonus=0.2)], conditions=TOOL)
trait("troll_hide", "Troll Hide", "Regeneration in darkness; knockback resistance",
      [ceffect("minecraft:regeneration", "dark"),
       attr("minecraft:generic.knockback_resistance", [0.1, 0.2, 0.3], key="armor/armor")])
trait("serpent_skin", "Serpent Skin", "Water breathing; more damage in water",
      [wielder("minecraft:water_breathing", [1]), cdmg(0.1, "in_water")])
trait("siren_ward", "Siren Ward", "Immune to the siren's charm", [cancel("iceandfire:siren_charm")],
      mod="iceandfire")
trait("inferno_shell", "Inferno Shell", "Fire resistance; immune to Ignis' Blazing Brand; less damage from Ignis",
      [wielder("minecraft:fire_resistance", [1]), cancel("cataclysm:blazing_brand"),
       reduce(0.05, attacker_tag=T_("ignis"))], mod="cataclysm")
trait("harbingers_bane", "Harbinger's Bane", "Immune to wither; less damage from the Harbinger",
      [cancel("minecraft:wither"), reduce(0.05, attacker_tag=T_("harbinger"))])
trait("ancient_guard", "Ancient Guard", "Knockback resistance; immune to the Curse of the Desert; less damage from the Ancient Remnant",
      [attr("minecraft:generic.knockback_resistance", [0.1, 0.2, 0.3], key="armor/armor"),
       cancel("cataclysm:curse_of_desert"), reduce(0.05, attacker_tag=T_("ancient_remnant"))], mod="cataclysm")
trait("heavy_blow", "Heavy Blow", "More knockback; slows targets",
      [attr("minecraft:generic.attack_knockback", [0.5, 1.0, 1.5]), target("minecraft:slowness", 1)],
      conditions=TOOL)
trait("second_wind", "Second Wind", "Survive one lethal hit every 10 minutes", [second_wind(600)], max_level=1)
trait("ghost_ward", "Ghost Ward", "Immune to Cataclysm's Ghost Sickness", [cancel("cataclysm:ghost_sickness")],
      mod="cataclysm", max_level=1)
trait("void_rift", "Void Rift", "Chance to dodge hits; less damage from the Ender Guardian",
      [reduce(dodge=0.02), reduce(0.05, attacker_tag=T_("ender_guardian"))], conditions=ARMOR)
trait("monstrous_charge", "Monstrous Charge", "More knockback; less damage from the Netherite Monstrosity",
      [attr("minecraft:generic.attack_knockback", [1.0, 2.0, 3.0]), reduce(0.05, attacker_tag=T_("netherite_monstrosity"))])
trait("cataclysm_bone", "Grave Bane", "More damage to Koboletons and the Maledictus; less damage from them", [cdmg(0.25, target_tag=T_("cataclysm_undead")), reduce(0.08, attacker_tag=T_("cataclysm_undead"))])
trait("rooted", "Rooted", "Repairs on grass or dirt; immune to hunger",
      [crepair(10, "on_block", "minecraft:dirt"), cancel("minecraft:hunger")])
trait("photosynthesis", "Photosynthesis", "Repairs in sunlight", [crepair(10, "sunlight")])
trait("armor_breaker", "Armor Breaker", "More damage the more armor the target has; more to Knight Phantoms",
      [cdmg(0.01, per_armor=True, max_bonus=0.25), cdmg(0.2, target_tag=T_("knight_phantoms"))], conditions=TOOL)
trait("fiery_forge", "Fiery Forge", "Fire resistance while worn", [wielder("minecraft:fire_resistance", [1])])
trait("ghast_bane", "Ghast Bane", "More damage to ghasts, the Ur-Ghast and Carminite ghasts; less damage from them", [cdmg(0.2, target_tag=T_("ghasts")), reduce(0.05, attacker_tag=T_("ghasts"))])
trait("yeti_hide", "Yeti Hide", "Immune to freezing and Frosted; less damage from ice creatures",
      [negate("minecraft:is_freezing", 0.34), cancel("twilightforest:frosted"),
       reduce(0.05, attacker_tag=T_("ice_creatures"))], mod="twilightforest")
trait("fire_dragonscale", "Fire Dragon Scales", "Armor: less fire damage, fire dragon breath included, and less damage from fire dragons",
      [negate(T_("dragon_fire"), 0.25), reduce(0.05, attacker_tag=T_("fire_dragons"))], conditions=ARMOR)
trait("ice_dragonscale", "Ice Dragon Scales", "Armor: less freezing damage, ice dragon breath included, immune to being frozen, and less damage from ice dragons",
      [negate(T_("dragon_ice"), 0.25), cancel("iceandfire:frozen"), reduce(0.05, attacker_tag=T_("ice_dragons"))],
      conditions=ARMOR, mod="iceandfire")
trait("lightning_dragonscale", "Lightning Dragon Scales", "Armor: less lightning damage, lightning dragon breath included, and less damage from lightning dragons",
      [negate(T_("dragon_lightning"), 0.25), reduce(0.05, attacker_tag=T_("lightning_dragons"))], conditions=ARMOR)
# Twilight Forest boss banes: each sits on materials from the boss before, so beating one helps with the next
trait("lich_bane", "Lich Bane", "More damage to the Twilight Lich and its minions; less damage from them",
      [cdmg(0.2, target_tag=T_("lich")), reduce(0.05, attacker_tag=T_("lich"))])
trait("hydra_bane", "Hydra Bane", "More damage to the Hydra; less damage from it",
      [cdmg(0.2, target_tag=T_("hydra")), reduce(0.05, attacker_tag=T_("hydra"))])
trait("snow_queen_bane", "Snow Queen Bane", "More damage to the Snow Queen and her guardians; less damage from them",
      [cdmg(0.2, target_tag=T_("snow_queen")), reduce(0.05, attacker_tag=T_("snow_queen"))])
trait("mirrored", "Mirrored", "Armor: immune to the Gorgon's stare and to Wither (the Cockatrice's gaze); less damage from both",
      [negate(T_("gorgon"), 1.0), cancel("minecraft:wither"), reduce(0.1, attacker_tag=T_("gaze_mobs"))],
      conditions=ARMOR, max_level=1)
trait("trophy_hunter", "Trophy Hunter", "Bosses killed with it have a 10% chance per level to drop one extra of their drops",
      [hook("trophy_hunter", value=0.1)], conditions=TOOL)
trait("bonded", "Bonded", "Grows with use: every 200 uses adds 2% damage and a 2% chance to save durability, up to 5 steps per level",
      [hook("bonded")], conditions=TOOL)
for _el, _name, _what in (("fire", "Fire", "sets the target ablaze"),
                          ("ice", "Ice", "freezes the target in place"),
                          ("lightning", "Lightning", "calls lightning on the target")):
    trait(f"dragon_strike_{_el}", f"Dragon Strike: {_name}",
          f"A hit {_what} and deals 15% more damage per level, once every 4 seconds, for 2 durability",
          [hook("dragon_strike", value=0.15, cost=2, interval=4, ids=[_el])], conditions=TOOL)
# ---------------------------------------------------------------- 0.14: traits for the new mods
# The Aether
trait("zanite_edge", "Zanite Edge", "Like Aether zanite tools: the more worn it is, the more damage and mining "
      "speed it has (up to +15% per level at no durability left)", [hook("zanite", value=0.15)], conditions=TOOL)
trait("gravitite_pulse", "Gravitite Pulse", "Hits lift the target off the ground like gravitite tools",
      [target("minecraft:levitation", 1)], conditions=TOOL)
trait("ambrosial", "Ambrosial", "More maximum health", [attr("minecraft:generic.max_health", [1.0, 2.0, 3.0, 4.0])],
      max_level=4)
trait("skyborn", "Skyborn", "Less fall damage; less damage from the Aether's bosses",
      [negate("minecraft:is_fall", 0.2), reduce(0.05, attacker_tag=T_("aether_bosses"))])
# The Undergarden
trait("utheric", "Utheric", "More damage to the Undergarden's rotspawn and other mobs; less damage from them",
      [cdmg(0.2, target_tag=T_("undergarden_mobs")), reduce(0.05, attacker_tag=T_("undergarden_mobs"))])
trait("forgotten_wrath", "Forgotten Wrath", "Much more damage to Undergarden mobs, like Forgotten tools; less "
      "damage from the Forgotten Guardian", [cdmg(0.35, target_tag=T_("undergarden_mobs")),
                                             reduce(0.08, attacker_tag=T_("forgotten_guardian"))], conditions=TOOL)
trait("regal_luster", "Regal Luster", "Luck and Fortune, from the Undergarden's royal gem",
      [attr("minecraft:generic.luck", [1.0, 2.0, 3.0]), enchant("minecraft:fortune", [1, 1, 2])])
# Botania
trait("mana_mend", "Mana Mend", "Repairs by drawing Botania mana from mana tablets and rings in your inventory "
      "(like manasteel gear); faster per level", [hook("mana_mend", value=1, cost=60, interval=2)])
trait("pixie_grace", "Pixie's Grace", "Chance to dodge a hit, like elementium armor's pixies",
      [reduce(dodge=0.03)], conditions=ARMOR)
trait("gaia_bane", "Gaia's Bane", "More damage to the Gaia Guardian; less damage from it",
      [cdmg(0.25, target_tag=T_("gaia_guardian")), reduce(0.08, attacker_tag=T_("gaia_guardian"))])
# Embers
trait("ashen_ward", "Ashen Ward", "Less fire and projectile damage, like the ashen cloak",
      [negate("minecraft:is_fire", 0.15), reduce(0.05, projectiles=True)], conditions=ARMOR)
trait("inflictor", "Inflictor", "Armor: after a hit, takes 10% less per level from the same kind of damage for 10 "
      "seconds, like the inflictor gem", [hook("inflictor", value=0.1, interval=10)], conditions=ARMOR)
trait("emberforged", "Emberforged", "Fire Aspect on weapons, and more damage in the Nether",
      [enchant("minecraft:fire_aspect", [1, 1, 2]), cdmg(0.1, "in_nether")], conditions=TOOL)
# Iron's Spells 'n Spellbooks: spell power per school, like their wizard armor
for _tid, _name, _attr, _what in (
        ("arcane_focus", "Arcane Focus", "spell_power", "spell power"),
        ("pyromancy", "Pyromancy", "fire_spell_power", "fire spell power"),
        ("cryomancy", "Cryomancy", "ice_spell_power", "ice spell power"),
        ("stormcasting", "Stormcasting", "lightning_spell_power", "lightning spell power"),
        ("divinity", "Divinity", "holy_spell_power", "holy spell power"),
        ("blood_pact", "Blood Pact", "blood_spell_power", "blood spell power"),
        ("evoker", "Evoker", "evocation_spell_power", "evocation spell power"),
        ("sculk_whisper", "Eldritch Whisper", "eldritch_spell_power", "eldritch spell power")):
    trait(_tid, _name, f"+5% {_what} per level (Iron's Spells)",
          [attr(f"irons_spellbooks:{_attr}", [0.05, 0.1, 0.15, 0.2])], max_level=4, mod="irons_spellbooks")
trait("mana_well", "Mana Well", "More Iron's Spells mana and mana regeneration",
      [attr("irons_spellbooks:max_mana", [25.0, 50.0, 75.0, 100.0]),
       attr("irons_spellbooks:mana_regen", [0.05, 0.1, 0.15, 0.2])], max_level=4, mod="irons_spellbooks")
trait("swift_casting", "Swift Casting", "Shorter Iron's Spells cooldowns and cast times",
      [attr("irons_spellbooks:cooldown_reduction", [0.04, 0.08, 0.12, 0.16]),
       attr("irons_spellbooks:cast_time_reduction", [0.04, 0.08, 0.12, 0.16])], max_level=4, mod="irons_spellbooks")
# Apotheosis (Apothic Attributes)
trait("keen_edge", "Keen Edge", "+3% critical strike chance per level (Apotheosis)",
      [attr("apothic_attributes:crit_chance", [0.03, 0.06, 0.09, 0.12])], max_level=4, mod="apothic_attributes")
trait("vampiric", "Vampiric", "Heals for 2% of damage dealt per level (Apotheosis life steal)",
      [attr("apothic_attributes:life_steal", [0.02, 0.04, 0.06, 0.08])], max_level=4, mod="apothic_attributes",
      conditions=TOOL)
trait("evasive", "Evasive", "+2% dodge chance per level (Apotheosis)",
      [attr("apothic_attributes:dodge_chance", [0.02, 0.04, 0.06, 0.08])], max_level=4, mod="apothic_attributes",
      conditions=ARMOR)
trait("armor_shredder", "Armor Shredder", "Hits ignore 5% of the target's armor per level (Apotheosis armor shred)",
      [attr("apothic_attributes:armor_shred", [0.05, 0.1, 0.15, 0.2])], max_level=4, mod="apothic_attributes",
      conditions=TOOL)
# Deeper and Darker
trait("echo_sense", "Echo Sense", "Mobs near you glow while you stand in the dark", [reveal(6, "dark")])
trait("wardens_resolve", "Warden's Resolve", "Immune to Darkness; less damage from the Warden and the Stalker",
      [cancel("minecraft:darkness"), reduce(0.08, attacker_tag=T_("wardens"))])
trait("sculk_bane", "Sculk Bane", "More damage to the Warden and sculk creatures; less damage from them", [cdmg(0.2, target_tag=T_("sculk_mobs")), reduce(0.05, attacker_tag=T_("sculk_mobs"))])
trait("soul_leech", "Soul Leech", "Heals you for 3% of the damage you deal per level",
      [onhit("life_steal", 0.03)], conditions=TOOL)
trait("soul_harvest", "Soul Harvest", "Kills give a few seconds of Regeneration",
      [hook("kill_effect", interval=4, effect="minecraft:regeneration")], conditions=TOOL)
# The Bumblezone
trait("hive_ambassador", "Hive Ambassador", "Immune to the Bumblezone's Wrath of the Hive",
      [cancel("the_bumblezone:wrath_of_the_hive")], max_level=1, mod="the_bumblezone")
trait("beenergized", "Beenergized", "The Bumblezone's Beenergized while worn: faster movement",
      [wielder("the_bumblezone:beenergized", [1, 1, 2])], mod="the_bumblezone")
trait("sticky_honey", "Sticky Honey", "Hits slow the target", [target("minecraft:slowness", 1)], conditions=TOOL)
# Signature mechanics for mods that had none (trait rework step 4; the hooks are in TraitEvents and ModHookEffect)
trait("hive_friend", "Hive Friend", "Bees won't target you while you wear or hold this", [hook("hive_friend")],
      max_level=1, mod="the_bumblezone")
trait("catch_of_the_day", "Catch of the Day", "Mobs you kill in water can drop a fishing catch (8% per level)",
      [hook("catch", value=0.08)], conditions=TOOL, mod="aquaculture")
trait("reel_in", "Reel In", "Fishing has a 10% chance per level to land one more of what you caught",
      [hook("reel", value=0.1)], mod="tide")
trait("hearty", "Hearty", "Food you eat restores 10% more per level while you wear or hold this", [hook("hearty", value=0.1)])
trait("antler_charge", "Antler Charge", "Sprinting hits knock the target far back", [hook("antler_charge", value=0.4)],
      conditions=TOOL)
trait("riposte", "Riposte", "Blocking with a shield makes your next hit within 3 seconds deal 10% more per level",
      [hook("riposte", value=0.1)])
trait("moon_mend", "Moon Mend", "Repairs itself under the moonlight", [crepair(15, "moonlight")])
trait("shell_retreat", "Shell Retreat", "Dropping below 30% health gives Resistance II for 3 seconds per level, once a minute",
      [hook("shell_retreat", value=3, interval=60)])
trait("lucky_catch", "Lucky Catch", "Fishing has a 5% chance per level to also land a treasure",
      [hook("lucky_catch", value=0.05)])
trait("wisdom", "Wisdom", "10% more experience from everything per level while you wear or hold this",
      [hook("wisdom", value=0.1)])
trait("kindred", "Kindred", "Your tamed pets within 16 blocks regenerate while you wear or hold this", [hook("kindred")])
trait("heat_sink", "Heat Sink", "Fire damage repairs this gear (2 durability per level)", [hook("heat_sink", value=2)])
trait("static_discharge", "Static Discharge", "Every 8th swing shocks enemies around the target for 2 damage per level",
      [hook("static_discharge", value=2)], conditions=TOOL)
trait("meat_grinder", "Meat Grinder", "Mobs you kill have a 10% chance per level to drop one more of their drops",
      [hook("meat_grinder", value=0.1)], conditions=TOOL)
trait("tail_drop", "Tail Drop",
      "Dropping below 25% health gives Speed II and Invisibility for 3 seconds per level, once every 2 minutes",
      [hook("tail_drop", value=3, interval=120)])
trait("echo_mark", "Echo Mark", "Arrows make what they hit glow for 5 seconds per level", [hook("echo_mark", value=5)])
trait("kindling", "Kindling", "Hitting a burning target sets the mobs around it on fire", [hook("kindling")],
      conditions=TOOL)
trait("dispel", "Dispel", "Hits have a 15% chance per level to remove one of the target's beneficial effects",
      [hook("dispel", value=0.15)], conditions=TOOL)
# fletching traits (Silent Gear arrows run no hit effects of their own, so these are read off the arrow in Java)
def arrow_effect(effect, seconds, amplifier=0):
    return hook("arrow_effect", value=seconds, amount=amplifier, effect=effect)


trait("keen_flight", "Keen Flight", "Arrows deal 5% more damage per level", [hook("arrow_damage", value=0.05)])
trait("raven_omen", "Raven Omen", "Arrows blind what they hit for 2 seconds per level",
      [arrow_effect("minecraft:blindness", 2)])
trait("pixie_dust", "Pixie Dust", "Arrows lift what they hit off the ground for 1 second per level",
      [arrow_effect("minecraft:levitation", 1)])
trait("manticore_sting", "Manticore Sting", "Arrows poison what they hit for 3 seconds per level",
      [arrow_effect("minecraft:poison", 3)])
trait("sapping_shot", "Sapping Shot", "Arrows weaken what they hit for 3 seconds per level",
      [arrow_effect("minecraft:weakness", 3)])
trait("paralyzing_sting", "Paralyzing Sting", "Arrows almost stop what they hit for 1.5 seconds per level",
      [arrow_effect("minecraft:slowness", 1.5, 3)])
trait("dazing_shot", "Dazing Shot", "Arrows make what they hit reel with nausea for 4 seconds per level",
      [arrow_effect("minecraft:nausea", 4)])
trait("shadow_shot", "Shadow Shot", "Arrows wrap what they hit in darkness for 3 seconds per level",
      [arrow_effect("minecraft:darkness", 3)])
trait("barbed_shot", "Barbed Shot", "Arrows leave a bleeding wound (Wither) for 2 seconds per level",
      [arrow_effect("minecraft:wither", 2)])
trait("starving_shot", "Starving Shot", "Arrows make what they hit hungry for 5 seconds per level",
      [arrow_effect("minecraft:hunger", 5, 1)])
trait("chilling_shot", "Chilling Shot", "Arrows slow what they hit for 2 seconds per level",
      [arrow_effect("minecraft:slowness", 2, 1)])
trait("feeding_frenzy", "Feeding Frenzy", "Each hit on the same target within 3 seconds deals 3% more per level, up to 4 more hits",
      [hook("feeding_frenzy", value=0.03)], conditions=TOOL, mod="hybrid_aquatic")
# Oritech and Industrial Foregoing
trait("energite_cell", "Energite Cell", "Holds 250k FE per level; spends 100 FE instead of durability",
      [energy(250000, 100)])
trait("flux_capacitor", "Flux Capacitor", "Holds 150k FE per level; each hit spends 300 FE for +8% damage per level",
      [energy(150000), hook("energy_strike", value=0.08, cost=300)], conditions=TOOL)
trait("overclocked", "Overclocked", "Holds 500k FE per level; spends 150 FE instead of durability and gives Haste "
      "while held", [energy(500000, 150), hook("energy_effect", cost=20, effect="minecraft:haste")])
trait("slime_bounce", "Slime Bounce", "Less fall damage and more knockback resistance, from pink slime",
      [negate("minecraft:is_fall", 0.25),
       attr("minecraft:generic.knockback_resistance", [0.1, 0.2, 0.3], key="armor/armor")])
# ---------------------------------------------------------------- generic versions of mod traits (any pack)
trait("steadfast", "Steadfast", "Immune to Weakness and Mining Fatigue",
      [cancel("minecraft:weakness", "minecraft:mining_fatigue")], max_level=1)
trait("deep_freeze", "Deep Freeze", "Hits freeze the target like powder snow (2 s per level)",
      [hook("deep_freeze")], conditions=TOOL)
trait("ward_shell", "Ward Shell", "Out of combat for 8 seconds, you regain absorption up to 2 hearts per level",
      [hook("ward_shell", value=4, interval=8)])
trait("experience_mend", "Experience Mend", "Repairs by spending your experience: 1 XP for 2 durability per level, "
      "every 2 seconds", [hook("xp_mend", amount=2, interval=2)])
trait("lucky_strike", "Lucky Strike", "5% chance per level for a hit to deal 50% more damage",
      [hook("lucky_strike", value=0.05, amount=0.5)], conditions=TOOL)
trait("grievous_wounds", "Grievous Wounds", "Targets you hit can't heal for 2 seconds per level",
      [hook("grievous", interval=2)], conditions=TOOL)
trait("chaos_strike", "Chaos Strike", "Each hit gives a random debuff: Slowness, Weakness, Poison, Wither or Glowing",
      [hook("primal_aspects", ids=["minecraft:slowness", "minecraft:weakness", "minecraft:poison", "minecraft:wither",
                                   "minecraft:glowing"])], conditions=TOOL)
trait("beastmaster", "Beastmaster", "Your tamed wolves, cats and other pets deal 10% more damage per level and take "
      "less", [hook("beastmaster", value=0.1)])
trait("blood_price", "Blood Price", "Each hit costs a little hunger for 10% more damage per level (not below 3 "
      "hunger)", [hook("blood_price", value=0.1, amount=1.0)], conditions=TOOL)
trait("bountiful_harvest", "Bountiful Harvest", "10% chance per level of an extra drop from fully grown crops",
      [hook("bountiful", value=0.1)], conditions=HARVEST)
trait("recall", "Recall", "Sneak-right-click to teleport to your bed (or world spawn); 5 minute cooldown, shorter "
      "per level", [hook("recall", interval=300)], max_level=3)
trait("forged", "Forged", "More armor", [attr("minecraft:generic.armor", [1.0, 2.0, 3.0], key="armor/armor")])
trait("charmed", "Charmed", "More luck", [attr("minecraft:generic.luck", [1.0, 2.0, 3.0])])
trait("tidal", "Tidal", "Water breathing", [wielder("minecraft:water_breathing", [1])])
trait("dread", "Dread", "Hits blind the target", [target("minecraft:blindness", 2)])
trait("kraken_grip", "Kraken Grip", "Hits pull the target toward you", [onhit("pull", 0.3)], conditions=TOOL)
trait("burrower", "Burrower", "Faster mining on dirt and sand", [mining("minecraft:mineable/shovel", 0.1)],
      conditions=HARVEST)
trait("scaled", "Scaled", "More armor", [attr("minecraft:generic.armor", [0.5, 1.0, 1.5], key="armor/armor")])

# Ore mods
trait("soul_forged", "Soul Forged", "Fire resistance with a full set", [wielder("minecraft:fire_resistance", [1], kind="full_set_only")])
trait("kinetic_absorb", "Kinetic Absorb", "Knockback resistance and less fall damage",
      [attr("minecraft:generic.knockback_resistance", [0.1, 0.2, 0.3], key="armor/armor"), negate("minecraft:is_fall", 0.1)])
trait("overreach", "Overreach", "More block reach",
      [attr("minecraft:player.block_interaction_range", [1.0, 2.0, 3.0])])
trait("worldbreaker", "Worldbreaker", "More damage to the Piglich; faster mining",
      [cdmg(0.2, target_tag=T_("piglich")), mining("minecraft:mineable/pickaxe", 0.1)])
trait("dense", "Dense", "Knockback resistance and armor toughness",
      [attr("minecraft:generic.knockback_resistance", [0.1, 0.2, 0.3], key="armor/armor"),
       attr("minecraft:generic.armor_toughness", [0.5, 1.0, 1.5], key="armor/armor")])
trait("quicksilver", "Quicksilver", "Poisons targets; faster attacks",
      [target("minecraft:poison", 2), attr("minecraft:generic.attack_speed", [0.05, 0.1, 0.15], op="add_multiplied_base")])
trait("fluorescent", "Fluorescent", "Mobs you hit glow", [target("minecraft:glowing", 5)])
trait("end_ward", "End Ward", "Less damage from endermen and End mobs", [reduce(0.1, attacker_tag=T_("end_mobs"))],
      conditions=ARMOR)

# Creatures, nature and vanilla
trait("debilitating_sting", "Debilitating Sting", "Hits give Alex's Mobs' Debilitating Sting",
      [target("alexsmobs:debilitating_sting", 2)], mod="alexsmobs", conditions=TOOL)
trait("survivor", "Survivor", "Chance to ignore a hit; Bug Pheromones keep arthropods neutral",
      [reduce(dodge=0.0125), ceffect("alexsmobs:bug_pheromones")], mod="alexsmobs")
trait("bloodletting", "Bloodletting", "Alex's Mobs' Soulsteal while held: life steal",
      [ceffect("alexsmobs:soulsteal")], mod="alexsmobs")
trait("antivenom", "Antivenom", "Alex's Mobs' Poison Resistance while worn", [ceffect("alexsmobs:poison_resistance")],
      mod="alexsmobs")
trait("void_ripper", "Void Ripper", "More damage in the End and to the Void Worm",
      [cdmg(0.15, "in_end"), cdmg(0.2, target_tag=T_("void_worm"))])
trait("lava_strider", "Lava Strider", "Alex's Mobs' Lava Vision in lava; fire resistance",
      [ceffect("alexsmobs:lava_vision", "in_lava"), ceffect("minecraft:fire_resistance", "in_lava")], mod="alexsmobs")
trait("echolocation", "Echolocation", "Mobs near you glow while you're underwater", [reveal(6, "in_water")])
trait("frenzy", "Frenzy", "Faster attacks", [attr("minecraft:generic.attack_speed", [0.05, 0.1, 0.15], op="add_multiplied_base")])
trait("serrated", "Serrated", "Targets bleed (wither)", [target("minecraft:wither", 1)], conditions=TOOL)
trait("venomous", "Venomous", "Poisons targets", [target("minecraft:poison", 2)], conditions=TOOL)
trait("death_roll", "Death Roll", "More damage to targets in water", [cdmg(0.15, in_water=True)])
trait("ambush", "Ambush", "More damage while falling onto a target", [cdmg(0.2, "falling")])
trait("dodge", "Dodge", "Chance to dodge arrows", [reduce(dodge=0.025, projectiles=True)], conditions=ARMOR)
trait("farsight", "Farsight", "Sneak to make nearby mobs glow", [reveal(8, "sneaking")])
trait("bounding", "Bounding", "Jump Boost while worn", [wielder("minecraft:jump_boost", [1, 1, 2])])
trait("grasp", "Grasp", "More block and entity reach",
      [attr("minecraft:player.block_interaction_range", [0.5, 1.0, 1.5]),
       attr("minecraft:player.entity_interaction_range", [0.5, 1.0, 1.5])])
trait("battering", "Battering", "More knockback", [attr("minecraft:generic.attack_knockback", [0.5, 1.0, 1.5])])
trait("shell_up", "Shell Up", "Resistance while sneaking", [ceffect("minecraft:resistance", "sneaking")])
trait("magma_bite", "Magma Bite", "More damage to fire-immune mobs; less damage from them", [cdmg(0.15, target_tag=T_("fire_immune")), reduce(0.05, attacker_tag=T_("fire_immune"))])
trait("spiked", "Spiked", "Thorns on armor", [enchant("minecraft:thorns", [1, 2, 3])], conditions=ARMOR)
trait("hibernate", "Hibernate", "Regeneration while sneaking", [ceffect("minecraft:regeneration", "sneaking")])
trait("stampede", "Stampede", "Faster sprinting", [ceffect("minecraft:speed", "sprinting")])
trait("ravager", "Ravager", "More knockback and knockback resistance",
      [attr("minecraft:generic.attack_knockback", [0.5, 1.0, 1.5]),
       attr("minecraft:generic.knockback_resistance", [0.05, 0.1, 0.15], key="armor/armor")])
trait("sand_runner", "Sand Runner", "Faster on sand", [ceffect("minecraft:speed", "on_block", block_tag="minecraft:sand")])
trait("searing", "Searing", "Fire resistance in lava", [ceffect("minecraft:fire_resistance", "in_lava")])
trait("binding", "Binding", "Hits pull mobs toward you", [onhit("pull", 0.2)], conditions=TOOL)
trait("sculk_silence", "Sculk Silence", "Immune to Darkness", [cancel("minecraft:darkness")])
trait("starborn", "Starborn", "Immune to wither; repairs slowly", [cancel("minecraft:wither"), crepair(10, "always")])
trait("conduit", "Conduit", "Water breathing and Conduit Power", [wielder("minecraft:water_breathing", [1]),
                                                                  ceffect("minecraft:conduit_power", "in_water")])
trait("tidecaller", "Tidecaller", "Conduit Power in water", [ceffect("minecraft:conduit_power", "in_water")])
trait("fireproof_core", "Fireproof Core", "The item can't burn", [fireproof()])
trait("warp_strike", "Warp Strike", "More damage while sprinting", [cdmg(0.1, "sprinting")])
trait("wind_rider", "Wind Rider", "Faster movement while held", [attr("minecraft:generic.movement_speed", [0.03, 0.06, 0.09], op="add_multiplied_base")])
trait("hungering", "Hungering", "Hits make the target hungry and weak", [target("minecraft:hunger", 3, amplifier=1),
      target("minecraft:weakness", 1)], conditions=TOOL)
trait("kinetic", "Kinetic", "Faster mining while sprinting", [ceffect("minecraft:haste", "sprinting")])

# Mod API traits: they call the other mod through ModApis.java and do nothing without it
trait("aureal_gilding", "Aureal Gilding", "Kills restore Aureal; +15% XP",
      [hook("aureal_kill", value=1, amount=0.15)])
trait("aureal_focus", "Aureal Focus", "Slowly restores Aureal while held or worn",
      [hook("aureal_regen", interval=30)])
trait("aureal_drain", "Aureal Drain", "Each hit spends 1 Aureal for +15% damage per level",
      [hook("aureal_strike", value=0.15, cost=1)], conditions=TOOL)
trait("vis_attuned", "Vis Attuned", "Repairs by drawing vis from the aura",
      [hook("aura_repair", value=1, cost=1, interval=10)])
trait("void_hunger", "Void Hunger", "Repairs quickly from the aura, but each repair adds flux",
      [hook("aura_repair", value=2, cost=1, interval=4, amount=0.5)])
trait("aura_mend", "Aura Mend", "Repairs from the aura", [hook("aura_repair", value=2, cost=1, interval=6)])
trait("primal_weave", "Primal Weave", "Repairs slowly from the aura",
      [hook("aura_repair", value=1, cost=1, interval=12)])
trait("ichor_flow", "Ichor Flow", "Repairs from the aura", [hook("aura_repair", value=1, cost=1, interval=8)])
trait("primal_aspects", "Primal Aspects", "Each hit applies a random primal aspect: Aer, Terra, Aqua, Ordo or Perditio",
      [hook("primal_aspects", ids=["minecraft:levitation", "minecraft:slowness", "minecraft:weakness",
                                   "minecraft:glowing", "minecraft:wither"])], conditions=TOOL)
trait("overcharge", "Overcharge", "Every 5th swing deals +50% damage per level",
      [hook("overcharge", value=0.5, amount=5)], conditions=TOOL)
trait("alienis_cap", "Alienis Cap", "Sneak and jump to blink 4 blocks ahead per level (3 s cooldown)",
      [hook("blink", value=4, interval=3)])
trait("spirit_bond", "Spirit Bond", "Your familiars and summoned spirits deal 15% more damage per level",
      [hook("familiar_boost", value=0.15)])
trait("soul_reaping", "Soul Reaping", "Undead you kill can drop soul shards (10% per level)",
      [hook("soul_shard", value=0.1)], conditions=TOOL)
trait("constellation", "Constellation", "Your attunement grants its effect: Aevitas regeneration, "
      "Armara resistance, Discidia strength, Evorsio haste, Vicio speed", [hook("constellation")], max_level=1)
trait("blood_thirst", "Blood Thirst", "Kills fill blood containers you carry (100 mB per level)",
      [hook("blood_fill", value=100)], conditions=TOOL)
trait("enchanted_weave", "Enchanted Weave", "More enchantability",
      [property_mod("silentgear:enchantment_value", 0.2)])
trait("empowered", "Empowered", "Holds 100k FE per level and spends 100 FE instead of each point of durability",
      [energy(100000, 100)])
trait("power_core", "Power Core", "Holds 200k FE per level; spends 50 FE instead of durability",
      [energy(200000, 50)])
trait("pulse", "Pulse", "Holds 50k FE per level and recharges 20 FE a second per level", [energy(50000, 100, 20)])
trait("travel_link", "Travel Link", "Right-click a Travel Anchor up to 32 blocks away per level to teleport onto it",
      [hook("travel_link", value=32, interval=1)])
trait("soul_binding", "Soul Binding", "Kills can fill an empty Soul Vial you carry (25% per level)",
      [hook("soul_vial", value=0.25)], conditions=TOOL)
trait("xp_resonance", "XP Resonance", "+25% XP per level from kills, poured into an XP tank you carry if you have one",
      [hook("xp_bonus", value=0.25, amount=1)], conditions=TOOL)
trait("ender_pocket", "Ender Pocket", "Mined drops go straight into your inventory", [hook("drops_to_inventory")],
      conditions=HARVEST, max_level=1)
trait("static_charge", "Static Charge", "Holds 100k FE per level; each hit spends 400 FE for +10% damage per level",
      [energy(100000), hook("energy_strike", value=0.1, cost=400)], conditions=TOOL)
trait("blazing_charge", "Blazing Charge", "Holds 100k FE per level; each hit spends 400 FE to burn the target",
      [energy(100000), hook("energy_strike", cost=400, amount=3)], conditions=TOOL)
trait("spirited", "Spirited", "Holds 200k FE per level; Jump Boost and Speed while charged (20 FE a second each)",
      [energy(200000), hook("energy_effect", cost=20, effect="minecraft:jump_boost"),
       hook("energy_effect", cost=20, effect="minecraft:speed")])
trait("nitro", "Nitro", "Holds 300k FE per level; kills spend 500 FE for 10 s of Haste",
      [energy(300000), hook("kill_effect", cost=500, interval=10, effect="minecraft:haste")], conditions=TOOL)
# ---- 0.19: signature traits for the 0.17 and 0.18 mods
trait("frostmaws_wrath", "Frostmaw's Wrath", "Hits slow the target hard and give Mining Fatigue, like Frostmaw's ice",
      [target("minecraft:slowness", 3, amplifier=1), target("minecraft:mining_fatigue", 3)], conditions=TOOL)
trait("elokosa_hunt", "Elokosa Hunt", "More damage at night, and Speed at night while held or worn",
      [cdmg(0.1, "night"), ceffect("minecraft:speed", "night")])
trait("bioluminescent", "Bioluminescent", "Night vision in the dark", [ceffect("minecraft:night_vision", "dark")])
trait("gronckle_forged", "Gronckle Forged", "Light and tough like Gronckle iron: faster movement and a chance not "
      "to use durability", [attr("minecraft:generic.movement_speed", [0.02, 0.04, 0.06], op="add_multiplied_base"),
                            durability(0.05)])
trait("paralytic_venom", "Paralytic Venom", "Hits nearly paralyse the target, like a Speed Stinger's sting",
      [target("minecraft:slowness", 2, amplifier=3), target("minecraft:weakness", 2)], conditions=TOOL)
trait("infinity_edge", "Infinity Edge", "20% more damage per level to bosses", [cdmg(0.2, target_tag="c:bosses")],
      conditions=TOOL)
trait("endest_warp", "Endest Warp", "Sneak and jump to blink 5 blocks ahead per level (2 s cooldown)",
      [hook("blink", value=5, interval=2)])
trait("dragons_vigor", "Dragon's Vigor", "Regeneration while your health is low", [ceffect("minecraft:regeneration",
      "low_health", scale=True)])
trait("emperors_venom", "Emperor's Venom", "Hits give strong poison and Weakness",
      [target("minecraft:poison", 3, amplifier=1), target("minecraft:weakness", 3)], conditions=TOOL)
trait("solar_flare", "Solar Flare", "More damage in daylight; fire resistance in sunlight",
      [cdmg(0.1, "day"), ceffect("minecraft:fire_resistance", "sunlight")])
trait("mermaids_grace", "Mermaid's Grace", "Dolphin's Grace in water", [ceffect("minecraft:dolphins_grace", "in_water")])
trait("matter_mastery", "Matter Mastery", "Haste while held or worn, and more block reach",
      [ceffect("minecraft:haste"), attr("minecraft:player.block_interaction_range", [0.5, 1.0, 1.5])])
trait("solar_cell", "Solar Cell", "Holds 100k FE per level and recharges 50 FE a second per level in sunlight",
      [energy(100000, 100), hook("solar_charge", amount=50)])
trait("energy_core", "Energy Core", "Holds 1M FE per level; spends 250 FE instead of durability", [energy(1000000, 250)])
trait("shield_capacitor", "Shield Capacitor", "Holds 4M FE per level; armor absorbs 10% of damage per level for "
      "2,000 FE per point", [energy(4000000, 250), hook("energy_shield", value=0.1, cost=2000)])
trait("me_link", "ME Link", "Sneak-right-click an ME Interface (or any storage) to bind; mined drops go there",
      [hook("linked_storage")], conditions=HARVEST, max_level=1)
trait("rs_link", "RS Link", "Sneak-right-click an RS Interface (or any storage) to bind; mined drops go there",
      [hook("linked_storage")], conditions=HARVEST, max_level=1)
trait("matter_charge", "Matter Charge", "Sneak-right-click to switch between 1x1 and 3x3 mining; repairs from "
      "Klein Stars (64 EMC a point)", [hook("area_mine", value=1), hook("emc_repair", cost=64, interval=5)],
      conditions=HARVEST)
trait("matter_collapse", "Matter Collapse", "Sneak-right-click to switch between 1x1, 3x3 and 5x5 mining; repairs "
      "from Klein Stars", [hook("area_mine", value=2), hook("emc_repair", cost=64, interval=3)], conditions=HARVEST)
trait("emc_condensing", "EMC Condensing", "Kills add EMC (8 per point of the mob's max health per level)",
      [hook("emc_kill", value=8)], conditions=TOOL)
trait("temporal", "Temporal", "Mining 8 blocks in quick succession gives 10 s of Haste",
      [hook("mine_streak", amount=8, interval=10, effect="minecraft:haste")], conditions=HARVEST)
trait("chronal", "Chronal", "Kills give 8 s of Haste", [hook("kill_effect", interval=8, effect="minecraft:haste")],
      conditions=TOOL)
trait("time_warp", "Time Warp", "Sneak-right-click a block to speed it up by 100 ticks per level (crops, furnaces, "
      "machines); costs 5 durability", [hook("time_warp", amount=100, cost=5, interval=1)])
trait("essence_harvest", "Essence Harvest", "10% chance per level of an extra essence from mature crops", [hook("essence_harvest", value=0.1, amount=6)], conditions=HARVEST, max_level=7)
trait("soul_siphon", "Soul Siphon", "Kills add half a soul per level to Soul Jars you carry",
      [hook("soul_jar", value=0.5)], conditions=TOOL)
trait("soulbound", "Soulbound", "Stays with you when you die", [hook("soulbound")], max_level=1)
trait("replant", "Replant", "Harvesting a grown crop replants it from its own seeds", [hook("replant")],
      conditions=HARVEST, max_level=1)
trait("radiation_shield", "Radiation Shield", "Armor blocks Mekanism radiation: 25% of a hazmat suit's shielding "
      "per level, shared over the pieces", [hook("radiation_shield", value=0.25)], conditions=ARMOR, max_level=4)
trait("wrench", "Wrench", "Sneak-right-click a block to rotate it", [hook("wrench")], max_level=1)
trait("spellbound", "Spellbound", "Hits cast the spell of the Ars Nouveau spell book or parchment in your offhand, "
      "using your mana (3 s cooldown, half a second less per level)", [hook("spellbound", interval=3)],
      conditions=TOOL)

# 0.35: Malum spirits and Thaumaturge primal crystals (ring settings and coatings, tools/compat_035.py). Each mixes
# an attribute (works on rings, armor and held tools) with something for weapons.
MB = "add_multiplied_base"
trait("sacred_spirit", "Sacred Spirit", "More healing received; more damage to undead",
      [attr("malum:healing_received", [0.05, 0.1, 0.15], op=MB), cdmg(0.1, target_tag="minecraft:undead")],
      mod="malum")
trait("wicked_spirit", "Wicked Spirit", "A little more attack damage from the weapon in hand (less from rings); hits "
      "weaken the target",
      [attr("minecraft:generic.attack_damage", [0.5, 1.0, 1.5], key="tool/mainhand"),
       attr("minecraft:generic.attack_damage", [0.25, 0.5, 0.75], key="curio/any"), target("minecraft:weakness", 1)],
      mod="malum")
trait("arcane_spirit", "Arcane Spirit", "More Arcane Resonance and Soul Ward capacity",
      [attr("malum:arcane_resonance", [0.05, 0.1, 0.15], op=MB), attr("malum:soul_ward_capacity", [1.0, 2.0, 3.0])],
      mod="malum")
trait("eldritch_spirit", "Eldritch Spirit", "More spirits from kills and better scythe handling; more damage",
      [attr("malum:spirit_spoils", [0.5, 1.0, 1.5]), attr("malum:scythe_proficiency", [0.5, 1.0, 1.5]), cdmg(0.05)],
      mod="malum")
trait("aqueous_spirit", "Aqueous Spirit", "Hold your breath longer and move faster in water",
      [attr("minecraft:generic.oxygen_bonus", [1.0, 2.0, 3.0]),
       attr("minecraft:generic.water_movement_efficiency", [0.15, 0.3, 0.45])], mod="malum")
trait("aerial_spirit", "Aerial Spirit", "Faster movement and longer safe falls",
      [attr("minecraft:generic.movement_speed", [0.03, 0.06, 0.09], op=MB),
       attr("minecraft:generic.safe_fall_distance", [1.0, 2.0, 3.0])], mod="malum")
trait("earthen_spirit", "Earthen Spirit", "More armor toughness and knockback resistance",
      [attr("minecraft:generic.armor_toughness", [0.5, 1.0, 1.5], key="armor/armor"),
       attr("minecraft:generic.knockback_resistance", [0.05, 0.1, 0.15])], mod="malum")
trait("infernal_spirit", "Infernal Spirit", "Burn for less time; weapons set targets alight",
      [attr("minecraft:generic.burning_time", [-0.2, -0.4, -0.6], op=MB), enchant("minecraft:fire_aspect", [1, 1, 2])],
      mod="malum")
trait("umbral_spirit", "Umbral Spirit", "Night vision and more damage in the dark",
      [ceffect("minecraft:night_vision", "dark"), cdmg(0.1, "dark")], mod="malum")
trait("aer_vis", "Aer", "Faster movement and higher jumps",
      [attr("minecraft:generic.movement_speed", [0.03, 0.06, 0.09], op=MB),
       attr("minecraft:generic.jump_strength", [0.05, 0.1, 0.15], op=MB)], mod="thaumaturge")
trait("aqua_vis", "Aqua", "Dolphin's Grace in water and more air",
      [ceffect("minecraft:dolphins_grace", "in_water"), attr("minecraft:generic.oxygen_bonus", [1.0, 2.0, 3.0])],
      mod="thaumaturge")
trait("ignis_vis", "Ignis", "Burn for less time; weapons set targets alight",
      [attr("minecraft:generic.burning_time", [-0.15, -0.3, -0.45], op=MB), enchant("minecraft:fire_aspect", [1, 1, 2])],
      mod="thaumaturge")
trait("ordo_vis", "Ordo", "Less damage taken; immune to Flux Taint and Vis Exhaust",
      [reduce(0.02), cancel("thaumaturge:flux_taint", "thaumaturge:vis_exhaust")], mod="thaumaturge")
trait("perditio_vis", "Perditio", "A little more attack damage from the weapon in hand (less from rings); hits "
      "wither the target",
      [attr("minecraft:generic.attack_damage", [0.5, 1.0, 1.5], key="tool/mainhand"),
       attr("minecraft:generic.attack_damage", [0.25, 0.5, 0.75], key="curio/any"), target("minecraft:wither", 1)],
      mod="thaumaturge")
trait("terra_vis", "Terra", "A little more health; chance to not use durability",
      [attr("minecraft:generic.max_health", [0.5, 1.0, 1.5]), durability(0.05)], mod="thaumaturge")
trait("vitium_vis", "Vitium", "More attack damage from the weapon in hand (less from rings), at the cost of luck",
      [attr("minecraft:generic.attack_damage", [0.75, 1.5, 2.25], key="tool/mainhand"),
       attr("minecraft:generic.attack_damage", [0.4, 0.75, 1.1], key="curio/any"),
       attr("minecraft:generic.luck", [-1.0, -2.0, -3.0])], mod="thaumaturge")

# 0.36: Vanilla Backport's Creaking Heart keeps its Creaking from harm while night lasts
trait("heartwood", "Heartwood", "Bark-hard: a little more armor and less damage taken, and it mends itself at night "
      "like a Creaking's heart", [attr("minecraft:generic.armor", [1.0, 2.0, 3.0]), reduce(0.02),
                                 crepair(20, "night")])


def set_bonus(tid, name, desc, effects):
    """A full set of armor with this trait gives these potion effects ([effect, level], ...)."""
    trait(tid, name, desc, [wielder(e, [lvl], kind="full_set_only") for e, lvl in effects], conditions=ARMOR,
          max_level=1)


set_bonus("set_dragonfire", "Dragonfire Plate", "Full set: Fire Resistance and Strength",
          [("minecraft:fire_resistance", 1), ("minecraft:strength", 1)])
set_bonus("set_frost", "Frost Plate", "Full set: Resistance", [("minecraft:resistance", 1)])
set_bonus("set_storm", "Storm Plate", "Full set: Speed II", [("minecraft:speed", 2)])
set_bonus("set_knight", "Knight's Bulwark", "Full set: Resistance", [("minecraft:resistance", 1)])
set_bonus("set_ender_wings", "Ender Wings", "Full set: Slow Falling, like End Gobber armor's glide",
          [("minecraft:slow_falling", 1)])
set_bonus("set_draconic", "Draconic Ward", "Full set: Regeneration", [("minecraft:regeneration", 1)])
set_bonus("set_red_matter", "Red Matter Plate", "Full set: Resistance and Fire Resistance",
          [("minecraft:resistance", 1), ("minecraft:fire_resistance", 1)])
trait("unbreakable", "Unbreakable", "Never loses durability, like this material's own tools in its mod",
      [hook("unbreakable")], max_level=1)
trait("mimic", "Mimic", "Repeats the strongest other trait on the gear, up to Mimic's level", [hook("mimic")])

# Silent Gear traits reused where they are exactly the idea (and their max levels)
SG_MAX_LEVEL = {"silentgear:magmatic": 1, "silentgear:fiery": 2}
SG = {"magmatic": "silentgear:magmatic", "fiery": "silentgear:fiery"}

# ---------------------------------------------------------------- who gets what: material -> [(trait, level, part)]
ASSIGN = {}


# 0.38: the eighteen new mods' traits (tools/compat_038.py)
import compat_038 as _c38  # noqa: E402

_c38.define_traits(trait, hook, reveal, crepair, ceffect, energy, TOOL, attr=attr)
import compat_039 as _c39  # noqa: E402
_c39.define_traits(trait, hook, reveal, crepair, ceffect, energy, TOOL, attr=attr)


def give(trait_id, level, *materials, part=None, fixed=False):
    """Gives the trait to the materials. The level comes from the material's stage (trait_sets.py) unless fixed is
    True, as for Essence Harvest, which climbs one level per Mystical Agriculture tier."""
    for m in materials:
        ASSIGN.setdefault(m, []).append((trait_id, level, part, fixed))


# Magic
give("source_attuned", 1, "source_gem")
give("mana_weave", 1, "magebloom_fiber")
give("spirit_reaper", 2, "soul_stained_steel")
give("soul_ward_halo", 1, "hallowed_gold")
give("malignant_conversion", 2, "malignant_pewter")
give("earthen_resonance", 2, "cthonic_gold")
give("soul_weave", 1, "soulwoven_silk", part="binding")
give("unyielding", 2, "obsidiansteel")
give("charmed", 1, "edelwood", part="rod")
give("dragonhide", 1, "arcane_dragon_scale", part="coating")
give("ordo_seal", 1, "amber")
give("tainted", 1, "taint_fibre", part="binding")
give("vis_weave", 1, "thaumic_fabric", part="lining")
give("vis_weave", 1, "thaumium", "void_metal")
give("undead_bane", 1, "dark_metal")  # 0.36: Born in Chaos's dark metal, forged against its undead hordes  # 0.35: Thaumaturge's own metals lower vis costs too
# 0.35: Malum's crafting gems carry Malum's attributes
give("infernal_spirit", 1, "blazing_quartz")
give("soul_ward_halo", 1, "refined_soulstone")
give("earthen_resonance", 1, "raw_brilliance")
give("soul_weave", 1, "esoteric_spool", part="binding")
give("mana_weave", 1, "blank_thread", part="binding")
give("adamant_will", 2, "adaminite")
give("primal_surge", 2, "mithminite")
give("frostproof", 1, "zeith_fur", part="lining")
give("undead_bane", 1, "arcane_silver")
give("verdant", 1, "silverleaf")
give("crimson_rite", 2, "crimson_alloy")
give("lucid", 2, "dream_metal")
give(SG["fiery"], 1, "crimson_metal")
give("aer_cap", 1, "fibric")
give("polished", 1, "salis")
give("disjunction", 1, "disjunction_cloth", part="lining")
give("tainted_coils", 1, "great_naga_scale", part="coating")
give("otherworld_sight", 1, "iesnium")
give("chant_ward", 1, "pewter")
give("shade", 1, "shadow_gem")
give("starlit", 2, "starmetal")
give("starlight_lens", 1, "rock_crystal")
give("lunar", 1, "selenite")
give("overgrown", 1, "wild_vines", part="binding")
give("vengeance_bane", 1, "dark_stick", part="rod")
give("lunar_fury", 1, "werewolf_fur", part="grip")
give("gilded", 1, "golden_string", part="binding")
give("bioluminescent", 1, "topaz_shard")
give("charmed", 1, "citrine_shard")
give("onyx_guard", 1, "onyx_shard")
give("sky_walker", 1, "moonstone_shard")
give("weightless", 1, "paltaeria")
give("gravity_well", 1, "stratine")
give("hardy", 1, "ender_dragonbone", part="rod")
# Tech
give("conductive", 1, "conductive_alloy", "quartz_enriched_copper")
give("end_ward", 2, "end_steel")
give("plunderer", 1, "enticing_crystal")
give("stormborn", 1, "weather_crystal")
give("foresight", 2, "prescient_crystal")
give("chaotic_overload", 2, "chaos_heart")
give("chaos_splinter", 1, "chaos_shard", part="coating")
give("thermocouple", 1, "constantan")
# rods are on tools, where a damage ward does nothing: Immersive Engineering's treated wood rotates blocks like its
# engineer's tools, Powah's dielectric rod shocks what it hits (trait rework step 1)
give("wrench", 1, "treated_wood", part="rod")
give("crippling", 1, "dielectric_rod", part="rod")
give("hardy", 1, "hemp_fiber", part="binding")
give("hardy", 1, "hemp_fabric", part="grip")
give("polished", 1, "chrome")
give(SG["magmatic"], 1, "nichrome", "blazegold", "fiery_ingot")
give("hardy", 1, "rope", part="binding")
give("budding_growth", 1, "certus_quartz")
give("crippling", 1, "charged_certus_quartz")
give("dark_edge", 1, "black_quartz")
give("restonia", 1, "restonia_crystal")
give("charmed", 1, "palis_crystal")
give("polished", 1, "diamatine_crystal")
give("void_edge", 1, "void_crystal")
give("plunderer", 1, "emeradic_crystal")
give("forged", 1, "enori_crystal")
give("restonia", 1, "empowered_restonia_crystal")
give("charmed", 1, "empowered_palis_crystal")
give("polished", 1, "empowered_diamatine_crystal")
give("void_edge", 1, "empowered_void_crystal")
give("plunderer", 1, "empowered_emeradic_crystal")
give("forged", 1, "empowered_enori_crystal")
give("fiery_forge", 1, "demon_metal")
give("wicked", 1, "evil_infused_iron")
give("temporal_guard", 2, "zeiton_steel")
give("artron_spark", 1, "artronic_gold")
give("collapsing_star", 2, "dwarf_star_alloy")
give("ferric_pull", 1, "ferricore")
give("sky_walker", 1, "celestigem")
give("eclipse", 2, "eclipse_alloy")
give("prosperous", 1, "prosperity")
give("hazmat_grip", 1, "plastic", part="rod")
give("kinetic", 1, "andesite_alloy")
give("wind_rider", 1, "amphithere_feather", part="fletching")
give("hungering", 1, "rotten_flesh")
# Adventure
give("dragonfire", 2, "dragonsteel_fire")
give("frostbite", 2, "dragonsteel_ice")
give("stormcaller", 2, "dragonsteel_lightning")
give("phasing", 2, "ghost_ingot")
give("troll_hide", 1, "troll_leather", part="lining")
give("serpent_skin", 1, "sea_serpent_scale", part="coating")
give("siren_ward", 1, "shiny_scale", part="coating")
give("inferno_shell", 2, "ignitium", part="coating")
give("harbingers_bane", 2, "witherite", part="coating")
give("ancient_guard", 2, "ancient_metal")
give("heavy_blow", 1, "black_steel")
give("second_wind", 1, "cursium")
give("ghost_ward", 1, "cursium")
give("void_rift", 2, "enderite")
give("monstrous_charge", 2, "monsterous_horn")
give("cataclysm_bone", 1, "koboleton_bone", part="rod")
give("rooted", 1, "ironwood_ingot")
give("photosynthesis", 1, "steeleaf_ingot")
give("armor_breaker", 2, "knightly_ingot")
give("fiery_forge", 1, "fiery_ingot")
give("ghast_bane", 1, "carminite")
give("dense", 1, "naga_scale")
give("yeti_hide", 1, "arctic_fur")
give("yeti_hide", 2, "alpha_yeti_fur")
give("forged", 1, "wrought_iron")
give("gilded", 1, "red_thread", part="binding")
give("charmed", 1, "emperors_cloth", part="lining")
give("venomous", 1, "naga_fang", part="tip")
give("tidal", 1, "blue_geode")
give("fiery_forge", 1, "red_geode")
give("chant_ward", 2, "purple_geode")
give("dense", 1, "monarch_scale", part="coating")
give("dread", 1, "nightmare_scale", part="coating")
give("crippling", 1, "basilisk_fang", part="tip")
give("ambush", 1, "mantis_claw", part="tip")
give("kraken_grip", 1, "kraken_tooth", part="tip")
give("burrower", 1, "worm_tooth", part="tip")
give("scaled", 1, "lizzy_scale", part="coating")
# Ores
give("soul_forged", 1, "allthemodium", "unobtainium_allthemodium_alloy")
give("kinetic_absorb", 2, "vibranium")
give("overreach", 1, "vibranium_allthemodium_alloy")
give("overreach", 2, "unobtainium_allthemodium_alloy")
give("worldbreaker", 2, "unobtainium_vibranium_alloy", "unobtainium")
give("dense", 1, "iridium")
give("quicksilver", 1, "cinnabar")
give("fluorescent", 1, "fluorite")
give("kinetic_absorb", 1, "gobber")
give("fiery_forge", 1, "gobber_nether")
give("end_ward", 2, "gobber_end")
# Creatures and vanilla
give("keen_flight", 1, "roadrunner_feather", part="fletching")
give("debilitating_sting", 1, "tarantula_hawk_wing")
give("survivor", 1, "cockroach_wing")
give("bloodletting", 1, "blood_sac")
give("antivenom", 1, "hemolymph_sac")
give("void_ripper", 2, "void_worm")
give("lava_strider", 1, "straddlite")
give("echolocation", 1, "whale_tooth")
give("frenzy", 1, "shark_tooth")
give("serrated", 1, "serrated_shark_tooth")
give("venomous", 1, "centipede_leg")
give("death_roll", 1, "crocodile")
give("ambush", 1, "dropbear_claw")
give("frenzy", 1, "elastic_tendon")
give("silentgear:light", 1, "emu_feather")
# signature mechanics (trait rework step 4): Aquaculture's hooks and metal, Tide's lines, Hybrid Aquatic's predators,
# the Bumblezone's honey
give("catch_of_the_day", 1, "diamond_hook", "glowstone_hook", "gold_hook", "heavy_hook", "iron_hook", "nether_star_hook",
     "obsidian_hook", "quartz_hook", "redstone_hook", "neptunium", part="tip")
give("catch_of_the_day", 1, "neptunium")
give("reel_in", 1, "copper_line", "diamond_line", "fishing_line", "golden_line", "iron_line", part="cord")
give("reel_in", 1, "fish_bone", part="rod")
give("feeding_frenzy", 1, "shark_tooth", "karkinos_claw", "crab_claw", part="tip")
give("hive_friend", 1, "honey_crystal", part="coating")
give("hive_friend", 1, "bee_stinger", part="tip")
# second batch: Farmer's Delight, Twilight Delight, Epic Knights, Hexerei, Spawn, Starcatcher
give("hearty", 1, "canvas", part="lining")
give("hearty", 1, "straw", part="binding")
give("antler_charge", 1, "deer_antler", part="tip")
give("riposte", 1, "steel_chainmail", part="lining")
give("moon_mend", 1, "selenite")
give("shell_retreat", 1, "snail_shell", "big_snail_shell", part="coating")
give("lucky_catch", 1, "elderscale", part="coating")
give("lucky_catch", 1, "lava_crab_claw", part="tip")
# third batch: the last mods without a mechanic of their own
give("wisdom", 1, "warden_tendril", part="binding")
give("kindred", 1, "silk", part="binding")
give("heat_sink", 1, "belzium")
give("heat_sink", 1, "belzium", part="coating")
give("static_discharge", 1, "chrome", "nichrome")
give("meat_grinder", 1, "pink_slime")
give("tail_drop", 1, "lizzy_scale", part="coating")
give("echo_mark", 1, "bat_wing", part="fletching")
give("kindling", 1, "lumisene", part="coating")
give("kindling", 1, "supplementaries_flax", part="binding")
give("dispel", 1, "disjunction_cloth", part="grip")

_c38.gives(give)
_c39.gives(give)

# ---- step 5: materials that only had Silent Gear's generic traits get one of ours, and identical sets are split
# fletchings (they had no traits at all, or only Light)
give("keen_flight", 1, "dragonfly_wing", part="fletching")
give("starving_shot", 1, "emu_feather", part="fletching")
give("dazing_shot", 1, "wilden_wing", part="fletching")
give("keen_flight", 2, "resplendent_feather", part="fletching")
give("echo_mark", 1, "resplendent_feather", part="fletching")
give("shadow_shot", 1, "awakened_feather", part="fletching")
give("raven_omen", 1, "raven_feather", part="fletching")
give("pixie_dust", 1, "pixie_wings", part="fletching")
give("manticore_sting", 1, "manticore_wing", part="fletching")
give("sapping_shot", 1, "brutalfly_wing", part="fletching")
give("paralyzing_sting", 1, "whole_tarantula_hawk_wing", part="fletching")
give("chilling_shot", 1, "blue_crystal_fin", part="fletching")
# settings (rings and bracelets)
give("ward_shell", 1, "abjuration_essence", part="setting")
give("dragons_vigor", 1, "bone_heart", part="setting")
give("ambrosial", 1, "lesser_soul_gem", part="setting")
give("divinity", 1, "divine_pearl", part="setting")
give("swiftness", 2, "eye_of_the_storm", part="setting")
give("frenzy", 2, "furious_pearl", part="setting")
give("searing", 1, "ignis_gem", part="setting")
give("farsight", 1, "gadfly_eye", part="setting")
give("echolocation", 1, "glutton_fish_eye", part="setting")
give("stampede", 1, "seed_of_chaos", part="setting")
give("harbingers_bane", 1, "withered_heart", part="setting")
give("troll_hide", 1, "zombie_heart", part="setting")
give("hazmat_grip", 1, "plague_pearl", part="setting")
# rods
give("kindling", 1, "blazing_bone", part="rod")
give("battering", 1, "bluff_rod", part="rod")
give("undead_bane", 1, "bone_handle", part="rod")
give("kraken_grip", 1, "crab_leg", part="rod")
give("echolocation", 1, "cuttlebone", part="rod")
give("trophy_hunter", 1, "dragonbone", part="rod")
give("catch_of_the_day", 1, "driftwood", part="rod")
give("heavy_blow", 1, "fused_bone", part="rod")
# tips
give("conductive", 1, "borer_essence", part="tip")
give("armor_breaker", 1, "chitin_claw", part="tip")
give("weakening", 1, "chitin_spike", part="tip")
give("grievous_wounds", 1, "glass_shard", part="tip")
give("deep_freeze", 1, "krampus_horn", part="tip")
give("venomous", 1, "lionfish_spike", part="tip")
give("crippling", 1, "sea_urchin_spine", "spider_mandible", part="tip")
give("blood_thirst", 1, "spikey_claws", part="tip")
give("prosperous", 1, "termite_shard", part="tip")
give("armor_breaker", 1, "typhonite_spike", part="tip")
give("lucky_strike", 1, "hippogryph_talon", part="tip")
# bindings
give("death_roll", 1, "algae", part="binding")
give("frenzy", 1, "carbon_fibre", part="binding")
give("verdant", 1, "moss_paste", part="binding")
give("conductive", 1, "quartz_fiber", part="binding")
give("mana_mend", 1, "red_string", part="binding")
give("heartwood", 1, "resin", part="binding")
give("swift_sneak", 1, "shed_snake_skin", part="lining")
give("grasp", 1, "twisting_vines", part="binding")
give("binding", 1, "weeping_vines", part="binding")
give("rooted", 1, "twistytwig", part="binding")
give("bountiful_harvest", 1, "straw", part="binding")
# grips and linings
give("dodge", 1, "tanned_leather", part="lining")
give("kinetic_absorb", 1, "treated_leather", part="lining")
give("ashen_ward", 1, "ash", part="lining")
give("shade", 1, "tattered_cloth", part="grip")
# heads and coatings
give("shell_up", 2, "amethyst_crab_shell", part="coating")
give("shell_retreat", 1, "crab_shell", part="coating")
give("radiation_shield", 1, "atomic_alloy", part="coating")
give("dense", 1, "reinforced_alloy", part="coating")
give("hardy", 1, "infused_alloy", part="coating")
give("unyielding", 2, "bedrockium")
give("unyielding", 2, "bedrockium", part="coating")
give("emberforged", 1, "blazegold")
give("utheric", 1, "cloggrum")
give("burrower", 1, "rogdorium")
give("mermaids_grace", 1, "crystallized_coral", part="coating")
give("spiked", 1, "deadly_nadder_scale", part="coating")
give("polished", 2, "diamond_lattice", part="coating")
give("hearty", 1, "dried_kelp")
give("ashen_ward", 2, "fireproof_scalemail", part="coating")
give("ashen_ward", 2, "fireproof_scalemail", part="lining")
give("gronckle_forged", 1, "gronckle_scale", part="coating")
give("kindling", 1, "hideous_zippleback_scale", part="coating")
give("charmed", 1, "hobgobbler_scale", part="coating")
give("fiery_forge", 1, "monstrous_nightmare_scale", part="coating")
give("shade", 1, "night_fury_scale", part="coating")
give("warp_strike", 1, "terrible_terror_scale", part="coating")
give("burrower", 1, "whispering_death_scale", part="coating")
give("insulated", 1, "hop_graphite")
give("infinity_edge", 2, "infinity_catalyst", part="coating")
give("scaled", 1, "insect_chitin", part="coating")
give("searing", 1, "magma_cream", part="coating")
give("conduit", 1, "nautilus_shell")
give("sky_walker", 1, "phantom_powder", part="coating")
give("plunderer", 1, "relic_gold")
give("heartwood", 1, "resin_brick", part="coating")
give("frostproof", 1, "sapphire")
give("dragons_vigor", 1, "dragonskin")
give("second_wind", 1, "diamond_heart")
give("bounding", 1, "maze_slime", part="lining")
give("lunar", 1, "lacrima")
give("tidecaller", 1, "water_essence")
give("dread", 1, "monster_skin", part="grip")
# step 7
give("kraken_grip", 1, "rope", part="binding")
# theme pass: Alex's Mobs. Claws, horns and teeth carry their signature on the tip too, where they're used
give("ambush", 1, "dropbear_claw", part="tip")
give("crippling", 1, "froststalker_horn", part="tip")
give("magma_bite", 1, "serpent_tooth", part="tip")
give("serrated", 1, "serrated_shark_tooth", part="tip")
give("echolocation", 1, "whale_tooth", part="tip")
give("collapsing_star", 1, "dwarf_star_alloy", part="tip")
# trait power pass: hard-to-get ring settings that only had a light utility trait get a strong one that works on rings
give("ambrosial", 1, "celestial_pearl", "withering_soul", "phylactery_shard", "mermaids_gem", part="setting")
give("ward_shell", 1, "gelum_gem", "dream_crystal", "void_worm_eye", part="setting")
give("swiftness", 1, "resonance_shard", part="setting")
give("troll_hide", 1, "exanimate_essence", part="setting")
give("ward_shell", 1, "elder_eye", "wraith_heart", part="setting")
give("ambrosial", 1, "withered_heart", part="setting")
give("grievous_wounds", 1, "crimson_gem")
give("void_edge", 1, "shadow_gem")
give("void_edge", 1, "smokey_quartz", part="tip")
give("scaled", 1, "nightmare_scale", part="coating")
# claws, horns and teeth used as a head get the edge their tip has
give("silentgear:jagged", 1, "dropbear_claw", "serpent_tooth", "serrated_shark_tooth")
give("silentgear:chilled", 1, "froststalker_horn")
give("silentgear:sharp", 1, "gazelle_horn")
# theme and difficulty read-through
give("quicksilver", 1, "quicksilver")
give("foresight", 1, "dream_metal")
give("wisdom", 1, "salis")
give("frenzy", 1, "fibric")
give("warp_strike", 1, "rifting")
give("overcharge", 1, "prometheum")
give("phasing", 1, "antimatter", part="coating")
give("phasing", 1, "phantom_bone", part="rod")
# leftovers: the last unused trait goes on Iron's wizard cloth, and Dragonfly Wing no longer copies Roadrunner Feather
give("sculk_whisper", 1, "magic_cloth", part="lining")
give("dazing_shot", 1, "dragonfly_wing", part="fletching")
give("antler_charge", 1, "moose_antler")
give("paralyzing_sting", 1, "tarantula_hawk_wing", part="fletching")
give("sapping_shot", 1, "cockroach_wing", part="fletching")
# fletchings whose traits did nothing on an arrow
give("keen_flight", 1, "amphithere_feather", "steeleaf_ingot", part="fletching")
give("pixie_dust", 1, "amphithere_feather", part="fletching")
give("barbed_shot", 1, "stymphalian_feather", part="fletching")  # a fletching is on arrows, where Dodge (worn armor) does nothing
give("farsight", 1, "farseer_arm")
give("lucky_catch", 1, "fish_bones")
give("crippling", 1, "froststalker_horn")
give("bounding", 1, "gazelle_horn")
give("serrated", 1, "komodo_spit")
give("grasp", 1, "lost_tentacle")
give("plunderer", 1, "racoon_tail")
give("shell_up", 1, "rocky_shell")
give("magma_bite", 1, "serpent_tooth")
give("spiked", 1, "spiked_scute")
give("hibernate", 1, "bear_fur")
give("stampede", 1, "bison_fur")
give("bounding", 1, "kangaroo_hide", part="lining")
give("overreach", 1, "myalite_crystal")
give("frenzy", 1, "bonded_leather", part="grip")
give("ravager", 1, "ravager_hide", part="grip")
give("chant_ward", 2, "ender_dragon_scale", part="coating")
give("hardy", 1, "silk", part="binding")
give("sand_runner", 1, "antlion_fur", part="lining")
give("death_roll", 1, "thrasher_tooth", part="tip")
give("phasing", 1, "karkinos_claw", part="tip")
give("steadfast", 1, "elderscale", part="coating")
give("searing", 1, "lava_crab_claw", part="tip")
give("undead_bane", 1, "soulscale", part="coating")
give("binding", 1, "chains")
give("warp_strike", 1, "ender_pearl")
give("sculk_silence", 1, "echo_shard")
give("starborn", 2, "nether_star")
give("conduit", 1, "heart_of_the_sea")
give("tidecaller", 1, "prismarine_rod", part="rod")
give("fireproof_core", 1, "netherite_rod", part="rod")

# Mod API traits
give("aureal_gilding", 2, "deorum")
give("aureal_focus", 1, "arcane_crystal")
give("aureal_drain", 1, "corrupted_arcane_crystal")
give("vis_attuned", 1, "thaumium")
give("void_hunger", 2, "void_metal")
give("aura_mend", 2, "mithrillium")
give("primal_weave", 1, "mithminite_handle")
give("primal_weave", 1, "mithminite_fabric", "adaminite_fabric", part="grip")
give("ichor_flow", 1, "ichorcloth_rod")
give("ichor_flow", 1, "ichor_cloth", part="grip")
give("primal_aspects", 2, "primordial_pearl")
give("overcharge", 1, "charged_void_metal")
give("alienis_cap", 1, "rifting")
give("spirit_bond", 1, "spirit_attuned_gem")
give("soul_reaping", 1, "arcane_gold")
give("constellation", 1, "celestial_crystal")
give("blood_thirst", 1, "dark_gem")
give("enchanted_weave", 1, "enchanted_string", "enchanted_metal")
give("enchanted_weave", 1, "enchanted_fabric", part="grip")
give("empowered", 1, "energetic_alloy")
give("empowered", 2, "vibrant_alloy", fixed=True)  # one step above Energetic Alloy
give("power_core", 1, "dark_steel")
give("pulse", 1, "pulsating_crystal")
give("travel_link", 1, "pulsating_alloy")
give("soul_binding", 1, "soularium")
give("xp_resonance", 1, "vibrant_crystal")
give("ender_pocket", 1, "ender_crystal")
give("static_charge", 1, "energized_steel")
give("blazing_charge", 1, "blazing_crystal")
give("power_core", 1, "niotic_crystal")
give("spirited", 1, "spirited_crystal")
give("nitro", 1, "nitro_crystal")
give("energy_core", 1, "draconium")
give("shield_capacitor", 1, "awakened_draconium")
give("me_link", 1, "fluix")
give("rs_link", 1, "quartz_enriched_iron")
give("matter_charge", 1, "dark_matter")
give("matter_collapse", 1, "red_matter")
give("emc_condensing", 1, "ianthium")
give("temporal", 1, "zeiton")
give("chronal", 1, "artron_crystal")
give("time_warp", 1, "time_crystal")
for lvl, mat in enumerate(("inferium", "prudentium", "tertium", "imperium", "supremium", "awakened_supremium",
                           "insanium"), start=1):
    give("essence_harvest", lvl, mat, fixed=True)
give("soul_siphon", 1, "soulium")
give("mimic", 1, "mimicream")

sys.path.insert(0, os.path.dirname(__file__))
from trait_sets import SIGNATURE_CAP, STAGE_LEVEL  # noqa: E402

# Crossroads alloys carry both parents' signature traits (alloy_defs.py), except Unbreakable
# Ice and Fire dragon scale coatings: each protects against its own element
for _el in ("fire", "ice", "lightning"):
    give(f"{_el}_dragonscale", 3, f"{_el}_dragonscale", part="coating")


# ---- step 8: one fusion trait per Crossroads alloy, joining its parents' themes (only effects that already exist)
def _kill(effect, seconds):
    return hook("kill_effect", interval=seconds, effect=effect)


_TOUGH = attr("minecraft:generic.armor_toughness", [0.5, 1.0, 1.5], key="armor/armor")
_KB_RES = attr("minecraft:generic.knockback_resistance", [0.1, 0.2, 0.3], key="armor/armor")
_SPEED = attr("minecraft:generic.movement_speed", [0.03, 0.06, 0.09], op="add_multiplied_base")
_ATK_SPEED = attr("minecraft:generic.attack_speed", [0.05, 0.1, 0.15], op="add_multiplied_base")
_LUCK = attr("minecraft:generic.luck", [0.5, 1.0, 1.5])
_REACH = attr("minecraft:player.block_interaction_range", [0.5, 1.0, 1.5])
_MAGIC = negate("minecraft:witch_resistant_to", 0.05)
_STONE = mining("minecraft:mineable/pickaxe", 0.1)
_UNDEAD = "minecraft:undead"
FUSION = [
    ("spirit_steel", "soul_engine", "Soul Engine", "Kills give 4 seconds of Strength; 2% less damage taken per level",
     [_kill("minecraft:strength", 4), reduce(0.02)]),
    ("arcane_conduit", "vis_current", "Vis Current", "Every 8th swing shocks enemies around the target for 1 damage per level; hits slow",
     [hook("static_discharge", value=1), target("minecraft:slowness", 1)]),
    ("starlit_fluix", "starlit_network", "Starlit Network", "At night under the open sky: 10% more damage per level, and mobs within 6 blocks per level glow",
     [cdmg(0.1, "open_sky_night"), reveal(6, "open_sky_night")]),
    ("sanctified_gold", "hallowed_aura", "Hallowed Aura", "15% more damage to undead per level; 5% more experience per level",
     [cdmg(0.15, target_tag=_UNDEAD), hook("wisdom", value=0.05)]),
    ("frostforged_steel", "frost_knight", "Frost Knight", "5% less melee damage per level; less freezing damage",
     [reduce(0.05, melee=True), negate("minecraft:is_freezing", 0.34)]),
    ("voidcursed_metal", "void_curse", "Void Curse", "Hits wither; 10% more damage per level in darkness",
     [target("minecraft:wither", 1), cdmg(0.1, "dark")]),
    ("draconic_matter", "dark_flux", "Dark Flux", "5% more damage per level; kills give 6 seconds of Haste",
     [cdmg(0.05), _kill("minecraft:haste", 6)]),
    ("awakened_red_matter", "awakened_matter", "Awakened Matter", "5% more damage per level; out of combat for 10 seconds, you regain absorption up to 1 heart per level",
     [cdmg(0.05), hook("ward_shell", value=2, interval=10)]),
    ("hellforged_steel", "hellfire", "Hellfire", "Hitting a burning target sets the mobs around it on fire; 10% more damage per level to fire-immune mobs",
     [hook("kindling"), cdmg(0.1, target_tag=T_("fire_immune"))]),
    ("stormcharged_steel", "thunderhead", "Thunderhead", "15% more damage per level in a thunderstorm; every 8th swing shocks enemies around the target for 2 damage per level",
     [cdmg(0.15, "storming"), hook("static_discharge", value=2)]),
    ("eclipsed_starmetal", "eclipse_star", "Eclipse Star", "10% more damage per level at night; night vision under the night sky",
     [cdmg(0.1, "night"), ceffect("minecraft:night_vision", "open_sky_night")]),
    ("abyssal_bedrockium", "abyssal_bulwark", "Abyssal Bulwark", "Less explosion damage and more knockback resistance",
     [negate("minecraft:is_explosion", 0.1), _KB_RES]),
    ("elvenguard_steel", "elven_guard", "Elven Guard", "2% chance per level to dodge a hit; Regeneration while your health is low",
     [reduce(dodge=0.02), ceffect("minecraft:regeneration", "low_health")]),
    ("skyborne_mithril", "sky_weave", "Sky Weave", "Less fall damage; faster movement",
     [negate("minecraft:is_fall", 0.15), _SPEED]),
    ("sunforged_pyrium", "sunfire", "Sunfire", "10% more damage per level in sunlight; fire resistance in sunlight",
     [cdmg(0.1, "sunlight"), ceffect("minecraft:fire_resistance", "sunlight")]),
    ("manaforged_draconium", "mana_shell", "Mana Shell", "Out of combat for 10 seconds, you regain absorption up to 1 heart per level; 5% more damage per level",
     [hook("ward_shell", value=2, interval=10), cdmg(0.05)]),
    ("overcharged_allthemodium", "overdrive", "Overdrive", "Every 4th swing deals 30% more damage per level",
     [hook("overcharge", value=0.3, amount=4)]),
    ("ironclad_composite", "ironclad", "Ironclad", "More armor toughness; 4% less projectile damage per level",
     [_TOUGH, reduce(0.04, projectiles=True)]),
    ("wraithbound_iesnium", "wraithbind", "Wraithbind", "Kills give 4 seconds of Invisibility; 10% more damage per level in darkness",
     [_kill("minecraft:invisibility", 4), cdmg(0.1, "dark")]),
    ("dreamstar_zeiton", "dream_haste", "Dream Haste", "Mining 6 blocks in quick succession gives 8 seconds of Haste; immune to Darkness",
     [hook("mine_streak", amount=6, interval=8, effect="minecraft:haste"), cancel("minecraft:darkness")]),
    ("resonant_conductium", "resonance", "Resonance", "Every 8th swing shocks enemies around the target for 1 damage per level; faster attacks",
     [hook("static_discharge", value=1), _ATK_SPEED]),
    ("endbound_alloy", "endbound", "Endbound", "15% more damage per level in the End; 6% less damage from End mobs per level",
     [cdmg(0.15, "in_end"), reduce(0.06, attacker_tag=T_("end_mobs"))]),
    ("sovereign_alloy", "sovereign", "Sovereign", "5% more damage and 3% less damage taken per level",
     [cdmg(0.05), reduce(0.03)]),
    ("bloomsteel", "bloom", "Bloom", "Repairs near flowers; 10% chance per level of an extra drop from grown crops",
     [crepair(10, "near_block", "minecraft:flowers"), hook("bountiful", value=0.1)]),
    ("aurelian_thaumium", "aurelian_weave", "Aurelian Weave", "5% more experience per level; repairs under the open sky",
     [hook("wisdom", value=0.05), crepair(15, "open_sky")]),
    ("cinderforged_steel", "cinderforge", "Cinderforge", "Hitting a burning target sets the mobs around it on fire; every 8th swing shocks enemies around the target for 1 damage per level",
     [hook("kindling"), hook("static_discharge", value=1)]),
    ("phantom_voidmetal", "phantom_edge", "Phantom Edge", "10% more damage per level in darkness; 2% chance per level to dodge a hit",
     [cdmg(0.1, "dark"), reduce(dodge=0.02)]),
    ("quartzsteel", "quartz_gearing", "Quartz Gearing", "Faster mining on stone; faster attacks",
     [_STONE, _ATK_SPEED]),
    ("skyborn_manasteel", "skyborn_mana", "Skyborn Mana", "Repairs under the open sky; less fall damage",
     [crepair(15, "open_sky"), negate("minecraft:is_fall", 0.1)]),
    ("elven_fluix", "elven_network", "Elven Network", "2% chance per level to dodge a hit; more block reach",
     [reduce(dodge=0.02), _REACH]),
    ("knightly_mithril", "spellknight", "Spellknight", "Less magic damage; more damage the more armor the target has",
     [_MAGIC, cdmg(0.01, per_armor=True, max_bonus=0.15)]),
    ("supreme_allthemodium", "supreme_harvest", "Supreme Harvest", "10% chance per level of an extra drop from grown crops; fire resistance in the Nether",
     [hook("bountiful", value=0.1), ceffect("minecraft:fire_resistance", "in_nether")]),
    ("draconic_vibranium", "draconic_momentum", "Draconic Momentum", "More knockback resistance; 10% more damage per level while sprinting",
     [_KB_RES, cdmg(0.1, "sprinting")]),
    ("hearthfire_cinnabar", "quickfire", "Quickfire", "Hits poison; hitting a burning target sets the mobs around it on fire",
     [target("minecraft:poison", 2), hook("kindling")]),
    ("frostpulse_steel", "frostpulse", "Frostpulse", "Hits freeze the target like powder snow; every 8th swing shocks enemies around the target for 1 damage per level",
     [hook("deep_freeze"), hook("static_discharge", value=1)]),
    ("chrono_gold", "chrono_rush", "Chrono Rush", "Kills give 6 seconds of Speed; faster attacks",
     [_kill("minecraft:speed", 6), _ATK_SPEED]),
    ("moonsilver", "moonsilver_bane", "Moonsilver", "10% more damage to undead per level; 15% more damage per level at full moon",
     [cdmg(0.1, target_tag=_UNDEAD), cdmg(0.15, "full_moon")]),
    ("ambergild", "amber_seal", "Amber Seal", "Immune to poison and wither; 10% more damage to undead per level",
     [cancel("minecraft:poison", "minecraft:wither"), cdmg(0.1, target_tag=_UNDEAD)]),
    ("shadowquartz_copper", "shadow_current", "Shadow Current", "10% more damage per level in darkness; faster mining on stone",
     [cdmg(0.1, "dark"), _STONE]),
    ("sourcesalt", "salted_source", "Salted Source", "5% more experience per level; more luck",
     [hook("wisdom", value=0.05), _LUCK]),
    ("fortune_crystal", "star_fortune", "Star Fortune", "More luck; Haste in daylight under the open sky",
     [_LUCK, ceffect("minecraft:haste", "sunlight")]),
    ("arc_chrome", "arc", "Arc", "Every 8th swing shocks enemies around the target for 2 damage per level; hits slow",
     [hook("static_discharge", value=2), target("minecraft:slowness", 1)]),
    ("umbral_arcanite", "umbral_thirst", "Umbral Thirst", "Heals you for 2% of the damage you deal per level; 10% more damage per level at night",
     [onhit("life_steal", 0.02), cdmg(0.1, "night")]),
    ("crimson_wyrmstone", "wyrm_rage", "Wyrm Rage", "Kills give 4 seconds of Strength; fire resistance in lava",
     [_kill("minecraft:strength", 4), ceffect("minecraft:fire_resistance", "in_lava")]),
    ("hellbound_obsidian", "hellbound", "Hellbound", "Less fire and explosion damage",
     [negate("minecraft:is_fire", 0.1), negate("minecraft:is_explosion", 0.05)]),
    ("soulgilt", "gilded_spirits", "Gilded Spirits", "5% more experience per level; kills give 4 seconds of Regeneration",
     [hook("wisdom", value=0.05), _kill("minecraft:regeneration", 4)]),
    ("celestial_concord", "concord", "Concord", "10% more damage per level under the open sky; slow falling while sneaking",
     [cdmg(0.1, "open_sky"), ceffect("minecraft:slow_falling", "sneaking")]),
    ("runeforged_mithril", "runeforged", "Runeforged", "Less fire and magic damage",
     [negate("minecraft:is_fire", 0.05), _MAGIC]),
    ("shadow_utherium", "shadow_rot", "Shadow Rot", "15% more damage to Undergarden mobs per level; 10% more damage per level in darkness",
     [cdmg(0.15, target_tag=T_("undergarden_mobs")), cdmg(0.1, "dark")]),
    ("chaos_slimesteel", "chaotic_bounce", "Chaotic Bounce", "Hits give a random effect: Levitation, Nausea or Slowness; less fall damage",
     [hook("primal_aspects", ids=["minecraft:levitation", "minecraft:nausea", "minecraft:slowness"]),
      negate("minecraft:is_fall", 0.2)]),
    ("mana_iridium", "dense_mana", "Dense Mana", "More armor toughness; 3% less damage taken per level",
     [_TOUGH, reduce(0.03)]),
    ("spirit_dynamo", "spirit_dynamo_rush", "Spirit Dynamo", "Speed and Jump Boost while sprinting",
     [ceffect("minecraft:speed", "sprinting"), ceffect("minecraft:jump_boost", "sprinting")]),
    ("vortex_steel", "vortex", "Vortex", "Hits pull the mobs around the target toward you; 4% less projectile damage per level",
     [onhit("gravity_well", 0.2), reduce(0.04, projectiles=True)]),
    ("elder_gaiasteel", "elder_growth", "Elder Growth", "4% less damage taken per level; Regeneration while your health is low",
     [reduce(0.04), ceffect("minecraft:regeneration", "low_health")]),
    ("primordial_ichorium", "primordial_ichor", "Primordial Ichor", "5% more damage per level; heals you for 2% of the damage you deal per level",
     [cdmg(0.05), onhit("life_steal", 0.02)]),
    ("collapsar_steel", "collapsar", "Collapsar", "Hits pull the mobs around the target toward you; more knockback resistance",
     [onhit("gravity_well", 0.25), _KB_RES]),
    ("nitroflame_dragonsteel", "nitroflame", "Nitroflame", "Kills give 8 seconds of Speed; hitting a burning target sets the mobs around it on fire",
     [_kill("minecraft:speed", 8), hook("kindling")]),
    ("umbral_mithminite", "umbral_surge", "Umbral Surge", "10% more damage per level in darkness; 5% chance per level for a hit to deal 50% more damage",
     [cdmg(0.1, "dark"), hook("lucky_strike", value=0.05, amount=0.5)]),
    ("imperial_perfection", "perfect_harvest", "Perfect Harvest", "10% chance per level of an extra drop from grown crops; bosses have a 5% chance per level to drop one extra",
     [hook("bountiful", value=0.1), hook("trophy_hunter", value=0.05)]),
    ("wyrmheart_gobber", "wyrmheart", "Wyrmheart", "Less magic damage; fire resistance in the Nether",
     [_MAGIC, ceffect("minecraft:fire_resistance", "in_nether")]),
    ("prescient_emerald", "prescience", "Prescience", "2% chance per level to dodge a melee hit; more luck",
     [reduce(dodge=0.02, melee=True), _LUCK]),
    ("chaotic_violet_matter", "chaotic_matter", "Chaotic Matter", "5% more damage per level; hits give Wither or Weakness at random",
     [cdmg(0.05), hook("primal_aspects", ids=["minecraft:wither", "minecraft:weakness"])]),
    ("matrix_unobtainium", "matrix_break", "Matrix Break", "Faster mining on stone; more block reach",
     [mining("minecraft:mineable/pickaxe", 0.15), _REACH]),
    ("gearwright_alloy", "clockwork", "Clockwork", "Faster attacks; faster mining on stone",
     [_ATK_SPEED, _STONE]),
    ("sanctum_silver", "sanctum", "Sanctum", "10% more damage to undead per level; repairs in sunlight",
     [cdmg(0.1, target_tag=_UNDEAD), crepair(15, "sunlight")]),
    ("solar_ember", "solar_ember_flare", "Solar Ember", "8% more damage per level by day; hitting a burning target sets the mobs around it on fire",
     [cdmg(0.08, "day"), hook("kindling")]),
    ("frostcircuit_steel", "frostcircuit", "Frostcircuit", "Hits freeze the target like powder snow; faster attacks",
     [hook("deep_freeze"), _ATK_SPEED]),
    ("mossbound_iron", "mossbound", "Mossbound", "Repairs while you stand on dirt or grass; more luck",
     [crepair(10, "on_block", "minecraft:dirt"), _LUCK]),
    ("skyglass", "skyglass_sight", "Skyglass", "Night vision under the night sky; less fall damage",
     [ceffect("minecraft:night_vision", "open_sky_night"), negate("minecraft:is_fall", 0.1)]),
    ("grimsteel", "grim_harvest", "Grim Harvest", "Kills give 4 seconds of Strength; hits wither",
     [_kill("minecraft:strength", 4), target("minecraft:wither", 1)]),
    ("quadrivium_gold", "quadrivium", "Quadrivium", "10% more experience per level; more luck",
     [hook("wisdom", value=0.1), _LUCK]),
    ("pulse_quartz_copper", "pulse_clock", "Pulse Clock", "Mining 6 blocks in quick succession gives 8 seconds of Haste; faster movement",
     [hook("mine_streak", amount=6, interval=8, effect="minecraft:haste"), _SPEED]),
    ("bulwark_steel", "bulwark", "Bulwark", "4% less damage taken per level; more armor toughness",
     [reduce(0.04), _TOUGH]),
    ("runic_starsteel", "runic_stars", "Runic Stars", "10% more damage per level at night under the open sky; less magic damage",
     [cdmg(0.1, "open_sky_night"), _MAGIC]),
    ("netherveil_steel", "netherveil", "Netherveil", "Mobs near you glow while you stand in the dark; 10% more damage to Nether mobs per level",
     [reveal(6, "dark"), cdmg(0.1, target_tag=T_("nether_mobs"))]),
    ("quantum_iridite", "quantum_shift", "Quantum Shift", "2% chance per level to dodge an arrow; faster movement",
     [reduce(dodge=0.02, projectiles=True), _SPEED]),
    ("infernal_dawnsteel", "infernal_dawn", "Infernal Dawn", "15% more damage per level in the Nether; less fire damage",
     [cdmg(0.15, "in_nether"), negate("minecraft:is_fire", 0.05)]),
    ("verdant_knightsteel", "verdant_knight", "Verdant Knight", "Repairs near leaves; 4% less melee damage per level",
     [crepair(15, "near_block", "minecraft:leaves"), reduce(0.04, melee=True)]),
    ("zephyr_celestium", "zephyr", "Zephyr", "Less fall damage; Speed under the open sky",
     [negate("minecraft:is_fall", 0.2), ceffect("minecraft:speed", "open_sky")]),
    ("dreadbastion_alloy", "dread_bastion", "Dread Bastion", "4% less damage taken per level; hits weaken",
     [reduce(0.04), target("minecraft:weakness", 2)]),
    ("prismatic_chaos", "prismatic", "Prismatic", "5% more damage per level; hits give a random effect: Glowing, Levitation, Slowness, Weakness or Nausea",
     [cdmg(0.05), hook("primal_aspects", ids=["minecraft:glowing", "minecraft:levitation", "minecraft:slowness",
                                             "minecraft:weakness", "minecraft:nausea"])]),
    ("spellwoven_zeiton", "spellwoven_time", "Spellwoven Time", "Faster attacks; 5% more experience per level",
     [_ATK_SPEED, hook("wisdom", value=0.05)]),
    ("bouncing_gildsteel", "gilded_bounce", "Gilded Bounce", "Less fall damage; more luck",
     [negate("minecraft:is_fall", 0.2), _LUCK]),
    ("stormbloom_dragonsteel", "stormbloom", "Stormbloom", "10% more damage per level in the rain; repairs in the rain",
     [cdmg(0.1, "raining"), crepair(15, "raining")]),
    ("glacial_gaiasteel", "glacial_guard", "Glacial Guard", "Less freezing damage; 4% less damage taken per level",
     [negate("minecraft:is_freezing", 0.34), reduce(0.04)]),
    ("umbral_eclipse", "total_eclipse", "Total Eclipse", "10% more damage per level at night; 2% chance per level to dodge a hit",
     [cdmg(0.1, "night"), reduce(dodge=0.02)]),
    ("event_horizon_alloy", "event_horizon", "Event Horizon", "Hits pull the mobs around the target toward you; 4% less damage taken per level",
     [onhit("gravity_well", 0.3), reduce(0.04)]),
    ("wyrmflame_draconium", "wyrmflame", "Wyrmflame", "Hitting a burning target sets the mobs around it on fire; 10% more damage to ice creatures per level",
     [hook("kindling"), cdmg(0.1, target_tag=T_("ice_creatures"))]),
    ("ichorglass_matrix", "ichorglass", "Ichorglass", "More block reach; heals you for 2% of the damage you deal per level",
     [_REACH, onhit("life_steal", 0.02)]),
    ("bountiful_insanite", "bountiful", "Bountiful", "10% chance per level of an extra drop from grown crops; mobs you kill have a 5% chance per level to drop one more",
     [hook("bountiful", value=0.1), hook("meat_grinder", value=0.05)]),
    ("doomforged_matter", "doomforged", "Doomforged", "Hits wither; 10% more damage to undead per level",
     [target("minecraft:wither", 2), cdmg(0.1, target_tag=_UNDEAD)]),
    ("starborn_vibranium", "starborn_drift", "Starborn Drift", "Slow falling while sneaking; 10% more damage per level at night under the open sky",
     [ceffect("minecraft:slow_falling", "sneaking"), cdmg(0.1, "open_sky_night")]),
    ("chaosforged_allthemodium", "chaosforged", "Chaosforged", "5% more damage per level; hits give Wither, Weakness or Slowness at random",
     [cdmg(0.05), hook("primal_aspects", ids=["minecraft:wither", "minecraft:weakness", "minecraft:slowness"])]),
    ("templar_steel", "templar", "Templar", "15% more damage to undead per level; 4% less melee damage per level",
     [cdmg(0.15, target_tag=_UNDEAD), reduce(0.04, melee=True)]),
    ("sherwood_steel", "sherwood", "Sherwood", "Repairs near leaves; 10% more damage per level while sneaking",
     [crepair(15, "near_block", "minecraft:leaves"), cdmg(0.1, "sneaking")]),
    ("dragonslayer_steel", "dragonslayer", "Dragonslayer", "20% more damage to dragons per level; less fire damage",
     [cdmg(0.2, target_tag=T_("dragons")), negate("minecraft:is_fire", 0.05)]),
    ("kinetic_brass", "kinetic_brass_drive", "Kinetic Drive", "Faster movement; faster mining on stone",
     [_SPEED, _STONE]),
    ("arcanists_steel", "arcanist", "Arcanist", "Less magic damage; 5% more experience per level",
     [_MAGIC, hook("wisdom", value=0.05)]),
    ("certus_electrum", "certus_spark", "Certus Spark", "Every 8th swing shocks enemies around the target for 1 damage per level; faster mining on stone",
     [hook("static_discharge", value=1), _STONE]),
    ("sylvan_zanite", "sylvan_edge", "Sylvan Edge", "Repairs near leaves; 5% more damage per level",
     [crepair(15, "near_block", "minecraft:leaves"), cdmg(0.05)]),
    ("luminous_fluix", "luminous", "Luminous", "Night vision in the dark; mobs near you glow while you stand in the dark",
     [ceffect("minecraft:night_vision", "dark"), reveal(4, "dark")]),
    ("skyleaf_steel", "skyleaf", "Skyleaf", "Less fall damage; repairs under the open sky",
     [negate("minecraft:is_fall", 0.15), crepair(15, "open_sky")]),
    ("runic_elementium", "runic_pixie", "Runic Pixie", "2% chance per level to dodge a hit; less magic damage",
     [reduce(dodge=0.02), _MAGIC]),
    ("terran_bulwark", "terran_bulwark_guard", "Terran Guard", "4% less damage taken per level; less explosion damage",
     [reduce(0.04), negate("minecraft:is_explosion", 0.05)]),
    ("bastion_knightmetal", "knight_bastion", "Knight's Bastion", "More armor toughness; 4% less melee damage per level",
     [_TOUGH, reduce(0.04, melee=True)]),
    ("radiant_nitro", "radiant", "Radiant", "Night vision in the dark; kills give 6 seconds of Speed",
     [ceffect("minecraft:night_vision", "dark"), _kill("minecraft:speed", 6)]),
    ("neutronic_draconium", "neutronic", "Neutronic", "More knockback resistance; 6% more damage per level",
     [_KB_RES, cdmg(0.06)]),
    ("eternium", "eternal", "Eternal", "6% more damage and 3% less damage taken per level",
     [cdmg(0.06), reduce(0.03)]),
]
FUSION_IDS = set()
for _alloy_id, _tid, _name, _desc, _effects in FUSION:
    assert _tid not in TRAITS, _tid
    trait(_tid, _name, _desc, _effects)
    FUSION_IDS.add(f"{NS}:{_tid}")

from alloy_defs import ALLOYS as _ALLOYS  # noqa: E402

for _alloy in _ALLOYS:
    for _parent in _alloy.parents:
        for _tid, _lvl, _part, _fixed in list(ASSIGN.get(_parent, [])):
            # full-set traits stay with their metal: an alloy has its own set bonus (tools/bonuses.py)
            if _part is None and _tid != "unbreakable" and not _tid.startswith("set_") and not _fixed:
                give(_tid, _lvl, _alloy.id)
for _alloy_id, _tid, _name, _desc, _effects in FUSION:
    give(_tid, 1, _alloy_id)

# Ideas not built yet, listed in the doc
PLANNED = {}


C = "silentcrossroads.configuration."
CONFIG_LANG = {
    C + "title": "Silent Crossroads",
    C + "addons": "Silent Gear add-ons", C + "area_tool_time_factor": "Area tool time factor",
    C + "hide_unavailable_materials": "Hide unavailable materials", C + "lunge_spear": "Lunge Spear dash",
    C + "lunge_damage_multiplier": "Lunge damage multiplier",
    C + "gale_spinner_damage_multiplier": "Gale Spinner damage multiplier",
    "tooltip.silentcrossroads.lunge_spear": "Hold use to charge, release to lunge forward and strike everything in front",
    C + "section.silentcrossroads.server.toml": "Trait settings",
    C + "section.silentcrossroads.server.toml.title": "Silent Crossroads trait settings",
    C + "disabled_traits": "Disabled traits",
    C + "energy": "Energy", C + "capacity_multiplier": "Capacity multiplier", C + "cost_multiplier": "Cost multiplier",
    C + "recharge_multiplier": "Self-recharge multiplier", C + "drill_energy_per_block": "Drill energy per block", C + "drill_speed_multiplier": "Drill speed multiplier", C + "drill_hud": "Drill readout beside the hotbar",
    C + "combat": "Combat", C + "damage_bonus_multiplier": "Damage bonus multiplier",
    C + "damage_reduction_multiplier": "Damage reduction multiplier",
    C + "second_wind_cooldown_multiplier": "Second Wind cooldown multiplier",
    C + "bonuses": "Set bonuses and combos", C + "set_bonuses": "Alloy set bonuses", C + "trait_combos": "Trait combos",
    C + "repair": "Repair", C + "repair_speed_multiplier": "Repair speed multiplier",
    C + "rewards": "Rewards", C + "reward_multiplier": "Kill and harvest reward multiplier",
    C + "mobility": "Teleports", C + "enable_travel_link": "Travel Link", C + "enable_blink": "Blink", C + "enable_recall": "Recall",
    C + "teleport_cooldown_multiplier": "Teleport cooldown multiplier",
    C + "mining": "Mining", C + "enable_area_mining": "Area mining", C + "max_area_radius": "Max area radius",
    C + "enable_linked_storage": "ME / RS link", C + "linked_storage_range": "Link range (0 = unlimited)",
    C + "enable_drops_to_inventory": "Ender Pocket", C + "enable_time_warp": "Time Warp",
    C + "time_warp_tick_multiplier": "Time Warp tick multiplier",
    # client options (ClientConfig.java): how gear is drawn
    C + "section.silentcrossroads.client.toml": "Look",
    C + "section.silentcrossroads.client.toml.title": "Silent Crossroads look",
    C + "gear_look": "Gear look", C + "gear_shading": "Gear shading", C + "shading_strength": "Shading strength",
    C + "shade_items": "Shade items", C + "shade_worn_armor": "Shade worn armor", C + "shade_projectiles": "Shade projectiles",
    C + "shade_models": "Shade 3D models", C + "vanilla_shapes": "Vanilla tool shapes",
    # startup options (StartupConfig.java): read when the game starts
    C + "section.silentcrossroads.startup.toml": "Pack settings",
    C + "section.silentcrossroads.startup.toml.title": "Silent Crossroads pack settings (restart to apply)",
    C + "disabled_alloys": "Disabled alloys",
}


OLD_TRAIT_MAX = {"knockback": 5, "swift_sneak": 2, "swiftness": 5, "weakening": 3, "withering": 3,
                 "mana_boost": 5, "mana_regen": 5, "spell_damage": 5}
AUTO_COATING = {}  # materials whose coating copies the main traits, so it also gets the signature


def sg_max_levels():
    out = {}
    for line in open(os.path.join(os.path.dirname(__file__), "silentgear_traits.txt")):
        if line.strip() and not line.startswith("#"):
            name, level = line.split()
            out[name] = int(level)
    return out


def difficulty_stage(d):
    """The game stage a difficulty score belongs to, as the README's tiers have it: early game up to 1.75, mid game
    up to 2.75, late game up to 3.75, endgame and the very top after that."""
    return "E" if d <= 1.75 else "M" if d <= 2.75 else "L" if d <= 3.75 else "X"


def stage_of(mid, mat):
    """Which stage's trait levels a material gets (trait_sets.STAGE_LEVEL). Set by hand where trait_sets.STAGE says
    for alloys; otherwise from how hard the material is to get (tools/metal_difficulty.py, alloy_difficulty for alloys),
    so a boss drop with a low mining tier still gets strong traits. The older hand-set stages and the mining tier only
    where there is no score."""
    import trait_sets
    import metal_difficulty as md
    from alloy_defs import BY_ID
    if mid in BY_ID:
        if mid in trait_sets.STAGE:  # set by hand (an alloy whose tier sits below one of its metals' stage)
            return trait_sets.STAGE[mid]
        # worked out here, not read from tools/alloy_difficulty.json: alloys.py writes that later in the build, so a
        # change to a metal's score would only reach its alloys' traits on the second run
        return difficulty_stage(md.alloy_difficulty(BY_ID[mid]))
    try:
        d = md.difficulty(mid)
    except Exception:
        d = None
    if d:
        return difficulty_stage(d)
    if mid in trait_sets.STAGE:  # set by hand before the difficulty scores, for what has no score
        return trait_sets.STAGE[mid]
    if mid in BY_ID:  # a Crossroads alloy: its strongest parent's stage
        from alloy_defs import material_file
        parents = [json.load(open(material_file(p, ROOT))) for p in BY_ID[mid].parents]
        return max((stage_of(p, m) for p, m in zip(BY_ID[mid].parents, parents)), key="EMLX".index)
    if mid in trait_sets.STAGE:
        return trait_sets.STAGE[mid]
    tier = mat["properties"].get("silentgear:main", {}).get("harvest_tier")
    return trait_sets.TIER_STAGE.get(tier.get("name") if isinstance(tier, dict) else None, "E")


def max_level(full_id, sg_max):
    ns_, name = full_id.split(":")
    if ns_ == "silentgear":
        return sg_max.get(name, 1)
    return TRAITS[name]["max_level"] if name in TRAITS else OLD_TRAIT_MAX.get(name, 3)


# Silent Gear's own traits that do something on a ring or bracelet (checked against Silent Gear 4.2.5's trait files:
# no tool/armor-only condition, and an effect that works from a worn curio)
SG_JEWELRY = {"bastion", "cursed", "cure_poison", "cure_wither", "kitty_vision", "lucky", "mighty", "moonwalker",
              "reach", "swift_swim", "turtle", "magnetic"}
# Our effect types and hooks that run while jewelry is worn (it ticks as equipped and adds its attributes)
JEWELRY_EFFECTS = {"silentgear:attribute", "silentgear:wielder_effect", "silentgear:cancel_effects",
                   f"{NS}:conditional_wielder_effect", f"{NS}:reveal"}
JEWELRY_HOOKS = {"energy_effect", "aureal_regen", "constellation", "ward_shell"}
JEWELRY_SKIPPED = []


AUTO_ROD_TIP = {}
# Silent Gear traits that only do something on armor or curios
SG_NOT_TOOL = {"bastion", "turtle", "swift_swim", "moonwalker", "snow_walker", "flame_ward", "kitty_vision",
               "void_ward", "cure_poison", "cure_wither", "flutter", "floatstoner"}


def worn_only(conditions):
    """Whether a trait's conditions only let it work on armor or curios (an "or" of those gear types)."""
    kinds = set()
    for c in conditions:
        values = c.get("values", []) if c.get("type") == "silentgear:or" else [c]
        for v in values:
            if v.get("type") != "silentgear:gear_type":
                return False
            kinds.add(v.get("gear_type"))
    return bool(kinds) and kinds <= {"silentgear:armor", "silentgear:curio"}


def works_on_tools(full):
    ns_, tid = full.split(":")
    if tid in ("unbreakable", "indestructible"):   # too strong to put on any gear through a two-ingot part
        return False
    if ns_ == "silentgear":
        return tid not in SG_NOT_TOOL
    t = TRAITS.get(tid)
    if not t:
        return True
    if t["conditions"] == ARMOR or worn_only(t["conditions"]):
        return False
    keys = []
    for e in t["effects"]:
        # Silent Gear runs incoming-damage effects for worn armor only (GearEvents, ARMOR_SLOTS)
        if e.get("type") in ("silentgear:negate_damage", f"{NS}:damage_reduction"):
            keys.append("armor")
            continue
        keys += list(e.get("attribute_modifiers", {})) + list(e.get("potion_effects", {}))
        if not e.get("attribute_modifiers") and not e.get("potion_effects"):
            keys.append("any")
    armorish = ("armor", "silentgear:armor", "silentgear:curio")
    return not (keys and all(str(k).startswith(armorish) for k in keys))


def works_on_jewelry(full):
    ns_, tid = full.split(":")
    if ns_ == "silentgear":
        return tid in SG_JEWELRY
    files = glob.glob(os.path.join(ROOT, "**", f"silentgear_traits/{tid}.json"), recursive=True)
    if not files:
        return False
    t = json.load(open(files[0]))
    for c in t.get("conditions", []):
        if c.get("gear_type") in ("silentgear:tool", "silentgear:armor", "silentgear:harvest_tool", "silentgear:weapon"):
            return False
    for e in t["effects"]:
        if e["type"] == "silentgear:attribute" and any(k.startswith(("all/", "curio")) for k in e["attribute_modifiers"]):
            return True
        if e["type"] == "silentgear:wielder_effect" and any(k in ("silentgear:curio", "silentgear:all")
                                                              for k in e["potion_effects"]):
            return True
        if e["type"] in JEWELRY_EFFECTS - {"silentgear:attribute", "silentgear:wielder_effect"}:
            return True
        if e["type"] == f"{NS}:mod_hook" and e["hook"] in JEWELRY_HOOKS:
            return True
    return False


def apply_sets():
    """Writes every listed part's traits from trait_sets.py, with levels from the material's stage."""
    sys.path.insert(0, os.path.dirname(__file__))
    import trait_sets
    sg_max = sg_max_levels()
    problems = []

    def entry(spec, stage, offset=0):
        name, level = spec, None
        delta = 0
        if "=" in spec:
            name, level = spec.split("=")[0], int(spec.split("=")[1])
        elif spec[-2:] in ("+1", "-1", "+2", "-2"):
            name, delta = spec[:-2], int(spec[-2:])
        full = f"{NS}:{name[3:]}" if name.startswith("sc:") else f"silentgear:{name}"
        bare = name[3:] if name.startswith("sc:") else name
        if name.startswith("sc:"):
            if bare not in TRAITS and bare not in OLD_TRAIT_MAX:
                problems.append(spec)
        elif bare not in sg_max:
            problems.append(spec)
        if level is None:
            base = (trait_sets.DRAWBACK_LEVEL if bare in trait_sets.DRAWBACKS else trait_sets.STAGE_LEVEL)[stage]
            level = base + delta + offset
        level = max(1, min(level, max_level(full, sg_max)))
        return {"conditions": [], "level": level, "trait": full}

    for mid, parts in trait_sets.S.items():
        path = os.path.join(MATS, f"{mid}.json")
        if not os.path.exists(path):
            problems.append(mid)
            continue
        mat = json.load(open(path))
        props = mat["properties"]
        stage = stage_of(mid, mat)
        for part, specs in parts.items():
            key = f"silentgear:{part}"
            if key not in props:
                problems.append(f"{mid}/{part}")
                continue
            props[key]["traits"] = [entry(sp, stage) for sp in specs]
            if part == "setting":
                kept = [t for t in props[key]["traits"] if works_on_jewelry(t["trait"])]
                JEWELRY_SKIPPED.extend(f"{mid}: {t['trait']}" for t in props[key]["traits"] if t not in kept)
                props[key]["traits"] = kept
        main_specs = [sp for sp in parts.get("main", [])
                      if sp.split("=")[0].rstrip("+-12").removeprefix("sc:") not in trait_sets.DRAWBACKS]
        if main_specs and "coating" not in parts and "silentgear:coating" in props:
            props["silentgear:coating"]["traits"] = [entry(sp, stage, -1) for sp in main_specs]
            AUTO_COATING[mid] = True
        # tool rods and tips (the upgrades Silent Gear Metalworks casts from any castable metal or gem): the material's
        # first tool traits one level lower, one on a rod and two on a tip
        for part, count in (("rod", 1), ("tip", 2)):
            key = f"silentgear:{part}"
            if main_specs and part not in parts and key in props and not props[key].get("traits"):
                usable = [e for e in (entry(sp, stage, -1) for sp in main_specs) if works_on_tools(e["trait"])]
                props[key]["traits"] = usable[:count]
                AUTO_ROD_TIP[f"{mid}/{part}"] = len(usable[:count])
        if main_specs and "setting" not in parts and "silentgear:setting" in props:
            # a gem's ring setting: its first two main traits that work on jewelry
            usable = [e for e in (entry(sp, stage, -1) for sp in main_specs) if works_on_jewelry(e["trait"])]
            props["silentgear:setting"]["traits"] = usable[:2]
        with open(path, "w") as f:
            json.dump(mat, f, indent=2, sort_keys=True)
            f.write("\n")
    return problems


def write(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")


# Traits merged into another that did the same thing (trait rework steps 2 and 3): retired id -> the trait that replaces
# it. Their files and names are removed, and every material that still names one gets the replacement instead (the
# higher level wins where a part ends up with both).
RETIRED = {
    "ancient_bone": "hardy", "silken": "hardy", "tied_fast": "hardy",
    "arcane_grain": "charmed", "citrine_luck": "charmed", "palis": "charmed", "regal": "charmed",
    "void_heart": "chant_ward",
    "dark_steel_core": "power_core", "niotic_charge": "power_core",
    "diamatine": "polished", "salis_mundus": "polished",
    "elastic": "frenzy", "supple": "frenzy",
    "emeradic": "plunderer", "enticing": "plunderer",
    "ender_lock": "end_ward", "ender_step": "end_ward",
    "enori": "forged",
    "infernal": "fiery_forge", "lava_wader": "fiery_forge", "magma_heart": "fiery_forge",
    "flock_strike": "battering", "rut": "battering",
    "froststeel_chill": "crippling", "petrify": "crippling", "static_shock": "crippling",
    "moonlit": "sky_walker",
    "naga_venom": "venomous",
    "septic_bite": "serrated",
    "thorns": "spiked",
    # step 3: near duplicates (the more-used trait's numbers stay) and the undead pair, now one two-way bane
    # step 6: one-off traits that did the same as a shared one
    "bandit": "plunderer", "piglich_greed": "plunderer", "myalite": "overreach", "serpent_coil": "dense",
    "royal_guard": "dense", "elder_guard": "steadfast", "topaz_glow": "bioluminescent", "frost_gore": "crippling",
    "insulated_fur": "yeti_hide", "angler": "lucky_catch", "gobber_glide": "kinetic_absorb",
    # step 7: Fleet Footed only ever sat on the Roadrunner Feather fletching, where a worn effect can't work
    "fleet_footed": "keen_flight",
    "mantis_strike": "ambush", "thrasher_bite": "death_roll", "crushing_claw": "phasing", "ender_scale": "chant_ward",
    "silver_bane": "undead_bane", "soul_ward": "undead_bane",
}


def retire():
    """Removes the retired traits' files and points every material at their replacements."""
    for old in RETIRED:
        for path in glob.glob(os.path.join(ROOT, "**", f"data/{NS}/silentgear_traits/{old}.json"), recursive=True):
            os.remove(path)
    full = {f"{NS}:{old}": f"{NS}:{new}" for old, new in RETIRED.items()}
    changed = 0
    for path in glob.glob(os.path.join(ROOT, "**", "silentgear_materials", "*.json"), recursive=True):
        if f"/{NS}/" not in path.replace(os.sep, "/"):
            continue
        mat = json.load(open(path))
        dirty = False
        for props in (mat.get("properties") or {}).values():
            if not isinstance(props, dict) or not props.get("traits"):
                continue
            merged = {}
            for t in props["traits"]:
                tid = full.get(t["trait"], t["trait"])
                dirty |= tid != t["trait"]
                if tid in merged:
                    dirty = True
                    merged[tid]["level"] = max(merged[tid]["level"], t.get("level", 1))
                else:
                    merged[tid] = {**t, "trait": tid}
            props["traits"] = list(merged.values())
        if dirty:
            changed += 1
            with open(path, "w") as f:
                json.dump(mat, f, indent=2, sort_keys=True)
                f.write("\n")
    return changed


# traits that do something on an arrow: Silent Gear arrows run no trait effects, only the hooks TraitEvents reads
# off the arrow's stack, so a fletching keeps these and nothing else
ARROW_HOOKS = {"arrow_effect", "arrow_damage", "echo_mark"}


def _arrow_traits():
    return {f"{NS}:{tid}" for tid, t in TRAITS.items()
            if any(e.get("type") == f"{NS}:mod_hook" and e.get("hook") in ARROW_HOOKS for e in t["effects"])}


# parts that only go on tools, bows and fishing rods: Silent Gear's armor and curio traits do nothing there
TOOL_ONLY_PARTS = {"tip", "rod", "binding", "grip", "cord"}
# step 7: parts with more than five traits, trimmed by hand (off-theme picks, or a second trait doing the same job)
TRIM = {
    "alpha_yeti_fur": {"mighty"}, "awakened_draconium": {"sturdy"}, "awakened_supremium": {"organic"},
    "bedrockium": {"sturdy"}, "chaos_heart": {"accelerate"}, "cursium": {"renew"},
    "dragonsteel_fire": {"chilled", "malleable"}, "dragonsteel_ice": {"venom", "malleable"},
    "dragonsteel_lightning": {"swift_swim", "malleable"}, "dwarf_star_alloy": {"hard"}, "gaia": {"renew"},
    "insanium": {"organic", "renew"}, "perfect_buddysteel": {"brilliant"},
    "dragonbone": {"hard"},
    "true_perfect_buddysteel": {"brilliant", "fortunate"}, "prudentium": {"organic", "lucky"}, "steeleaf_ingot": {"flexible"},
    "unobtainium_vibranium_alloy": {"cure_wither"},
    # theme pass
    "hemolymph_sac": {"cure_poison"},  # Antivenom already gives Poison Resistance
}


ALLOY_SLOTS = 6        # an alloy joins two or more materials, so one more slot than a plain material
ALLOY_INHERITED = 4    # of ours it inherits, beside its fusion trait


def _parent_parts(mid):
    """Each parent's material properties (ours, or the copy of another mod's metal), in the alloy's order."""
    from alloy_defs import BY_ID, material_file
    out = []
    for parent in BY_ID[mid].parents:
        try:
            out.append((json.load(open(material_file(parent, ROOT))).get("properties") or {}))
        except OSError:
            pass
    return out


def alloy_inherit(mid, mat):
    """An alloy carries its parents' (already cleaned) traits, part by part, at the higher level of the two.
    Set bonuses and Unbreakable stay with the metal: an alloy has its own set bonus (tools/bonuses.py)."""
    changed = False
    for key, props in (mat.get("properties") or {}).items():
        if not isinstance(props, dict) or "traits" not in props and key != "silentgear:main":
            continue
        lst = props.setdefault("traits", [])
        have = {t["trait"]: t for t in lst}
        for pp in _parent_parts(mid):
            for t in (pp.get(key) or {}).get("traits", []):
                tid = t["trait"]
                if tid.split(":")[1].startswith("set_") or tid == f"{NS}:unbreakable":
                    continue
                if tid in have:
                    have[tid]["level"] = max(have[tid]["level"], t.get("level", 1))
                else:
                    have[tid] = {"conditions": [], "level": t.get("level", 1), "trait": tid}
                    lst.append(have[tid])
                    changed = True
    return changed


_STRENGTH = None


def _trait_strength():
    """trait id -> how strong it is at level 2 (tools/trait_power.py; Silent Gear's from the balance table)."""
    global _STRENGTH
    if _STRENGTH is None:
        import trait_power
        import metal_difficulty as md
        ours = trait_power.load_traits()
        cache = {}

        def strength(tid):
            if tid not in cache:
                ns_, name = tid.split(":")
                cache[tid] = (trait_power.typical(ours[name]) if ns_ == NS and name in ours
                              else md.TRAIT_VALUE.get(name, 1.0) * trait_power.SG_POINTS_PER_UNIT * 2)
            return cache[tid]
        _STRENGTH = strength
    return _STRENGTH


def alloy_trim(mid, part, ids):
    """The traits to drop from one part of an alloy, six slots in all: its fusion trait, then up to four of ours taken
    from each parent in turn (the alloy's own picks first), then generic traits the same way. Set bonuses and
    Unbreakable cost nothing and always stay."""
    free = {t for t in ids if t.split(":")[1].startswith("set_") or t == f"{NS}:unbreakable"}
    counted = [t for t in ids if t not in free]
    fusion = [t for t in counted if t in FUSION_IDS]
    parents = [[t["trait"] for t in (pp.get(f"silentgear:{part}") or {}).get("traits", [])] for pp in _parent_parts(mid)]

    strength = _trait_strength()

    def round_robin(pool, limit):
        # each parent's traits strongest first, so an alloy keeps what its metals do best
        groups = [sorted((t for t in g if t in pool), key=lambda t: -strength(t)) for g in parents]
        from_parents = {t for g in groups for t in g}
        groups.insert(0, [t for t in pool if t not in from_parents])
        kept = []
        while len(kept) < limit and any(groups):
            for g in groups:
                while g and g[0] in kept:
                    g.pop(0)
                if g and len(kept) < limit:
                    kept.append(g.pop(0))
        return kept

    ours = round_robin([t for t in counted if t.startswith(NS + ":") and t not in FUSION_IDS], ALLOY_INHERITED)
    generic = round_robin([t for t in counted if not t.startswith(NS + ":")],
                          max(0, ALLOY_SLOTS - len(fusion) - len(ours)))
    return set(counted) - set(fusion) - set(ours) - set(generic)


def tidy():
    """Step 7 and 8 cleanup on every material, after all traits are on (alloys also trimmed by alloy_trim): drop a Silent Gear trait that one of ours
    already covers on the same part (ours takes the higher level), and durability or repair traits next to
    Unbreakable, which never loses durability. See material_review.py."""
    from material_review import SAME_AS_SG, DURABILITY
    global ARROW_TRAITS
    ARROW_TRAITS = _arrow_traits()
    alloys = {a["id"] for a in json.load(open(os.path.join(ROOT, f"assets/{NS}/alloys.json")))}
    sg_max, dropped = sg_max_levels(), 0
    paths = [p for p in glob.glob(os.path.join(ROOT, "**", "silentgear_materials", "*.json"), recursive=True)
             if f"/{NS}/" in p.replace(os.sep, "/")]
    # alloys last: their trim looks at their parents' cleaned traits
    paths.sort(key=lambda p: os.path.basename(p)[:-5] in alloys)
    for path in paths:
        mid = os.path.basename(path)[:-5]
        mat, dirty = json.load(open(path)), False
        if mid in alloys:
            dirty = alloy_inherit(mid, mat)
        for props in (mat.get("properties") or {}).values():
            if not isinstance(props, dict) or not props.get("traits"):
                continue
            lst = props["traits"]
            by_id = {t["trait"]: t for t in lst}
            drop = set()
            for ours, sg in SAME_AS_SG.items():
                mine = by_id.get(f"{NS}:{ours}")
                for name in sg:
                    theirs = by_id.get(f"silentgear:{name}")
                    if mine and theirs:
                        mine["level"] = min(max(mine["level"], theirs["level"]), max_level(mine["trait"], sg_max))
                        drop.add(theirs["trait"])
            if f"{NS}:unbreakable" in by_id:
                drop |= set(by_id) & DURABILITY
            drop |= {f"silentgear:{t}" for t in TRIM.get(os.path.basename(path)[:-5], ())} & set(by_id)
            part = next(k for k, v in mat["properties"].items() if v is props).split(":")[1]
            if part in TOOL_ONLY_PARTS:
                drop |= {t for t in by_id if t.startswith("silentgear:") and t.split(":")[1] in SG_NOT_TOOL}
            if props is (mat.get("properties") or {}).get("silentgear:fletching"):
                drop |= set(by_id) - ARROW_TRAITS
            if mid in alloys:
                drop |= alloy_trim(mid, part, [t["trait"] for t in lst if t["trait"] not in drop])
            if drop:
                lst[:] = [t for t in lst if t["trait"] not in drop]
                dirty, dropped = True, dropped + len(drop)
        if dirty:
            with open(path, "w") as f:
                json.dump(mat, f, indent=2, sort_keys=True)
                f.write("\n")
    return dropped


def main():
    # traits
    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    mods = set()
    for tid, t in TRAITS.items():
        base = f"compat/{t['mod']}/" if t["mod"] else ""
        if t["mod"]:
            mods.add(t["mod"])
        write(f"{base}data/{NS}/silentgear_traits/{tid}.json", {
            "conditions": t["conditions"], "effects": t["effects"], "max_level": t["max_level"],
            "name": {"translate": f"trait.{NS}.{tid}"}, "description": {"translate": f"trait.{NS}.{tid}.desc"},
        })
        lang[f"trait.{NS}.{tid}"] = t["name"]
        lang[f"trait.{NS}.{tid}.desc"] = t["desc"]
    lang.update({
        "message.silentcrossroads.link_set": "Mined drops will go to %s at %s",
        "message.silentcrossroads.link_no_storage": "That block can't hold items",
        "message.silentcrossroads.area_mine": "Area mining: %sx%s",
        "tooltip.silentcrossroads.energy": "Energy: %s / %s FE",
        "tooltip.silentcrossroads.bond": "Bond: %s / %s (+%s%%)",
        "jei.silentcrossroads.gear_forge_alloys": "Gear Forge: Crossroads Alloys",
        "jei.silentcrossroads.gear_forge_alloys.tip": "Pour both metals into the Gear Forge basin in equal amounts and Mix; cast the molten alloy on an ingot cast",
        "jei.silentcrossroads.set_info": "A full set of Silent Gear armor with %s plates gives a set bonus:",
        "jei.silentcrossroads.set_info.more": "See Set Bonuses in the Crossroads Guide.",
        "jei.silentcrossroads.gear_forge_info": "The Gear Forge mixes molten metals from the Foundry into Crossroads alloys: equal amounts of each metal in its basin, then Mix. The Crossroads Guide shows how to build it, block by block.",
        "message.silentcrossroads.gear_forge.crossroads_ratio": "%s needs equal amounts of each of its metals",
        # stand-ins for other add-ons' materials of items Silent Crossroads already covers (resources/compat/)
        "material.silentcrossroads.switched_off": "Switched off (Silent Crossroads covers this item)",
        **CONFIG_LANG,
    })
    for old in RETIRED:
        lang.pop(f"trait.{NS}.{old}", None)
        lang.pop(f"trait.{NS}.{old}.desc", None)
    write(f"assets/{NS}/lang/en_us.json", lang)
    # entity tags
    for name, ids in DAMAGE_TAGS.items():
        write(f"data/{NS}/tags/damage_type/{name}.json",
              {"replace": False, "values": [{"id": i, "required": False} for i in ids]})
    for name, ids in ENTITY_TAGS.items():
        write(f"data/{NS}/tags/entity_type/{name}.json",
              {"replace": False, "values": [{"id": i, "required": False} for i in ids]})
    for mod in mods:
        mcmeta = os.path.join(ROOT, f"compat/{mod}/pack.mcmeta")
        if not os.path.exists(mcmeta):
            write(f"compat/{mod}/pack.mcmeta",
                  {"pack": {"description": f"Silent Crossroads: {mod} compatibility", "pack_format": 34}})
    # flavor traits from trait_sets.py, then the signature traits on top
    missing = apply_sets()
    for mid, entries in ASSIGN.items():
        path = os.path.join(MATS, f"{mid}.json")
        if not os.path.exists(path):
            missing.append(mid)
            continue
        mat = json.load(open(path))
        props = mat["properties"]
        for tid, level, part, fixed in entries:
            if not fixed:
                level = min(STAGE_LEVEL[stage_of(mid, mat)], SIGNATURE_CAP.get(tid, 99))
            level = min(level, TRAITS[tid]["max_level"] if tid in TRAITS else SG_MAX_LEVEL.get(tid, 1))
            parts = [f"silentgear:{part}"] if part else (["silentgear:main"] if "silentgear:main" in props
                                                          else [next(iter(props))])
            full = tid if ":" in tid else f"{NS}:{tid}"
            for p in parts:
                if p not in props:
                    missing.append(f"{mid}/{p}")
                    continue
                lst = props[p].setdefault("traits", [])
                lst[:] = [x for x in lst if x["trait"] != full]
                lst.append({"conditions": [], "level": level, "trait": full})
            if part is None and AUTO_COATING.get(mid):
                # a high-tier coating carries the signature too, one level lower
                coat = props["silentgear:coating"]["traits"]
                coat[:] = [x for x in coat if x["trait"] != full]
                coat.append({"conditions": [], "level": max(1, level - 1), "trait": full})
        for prop in props.values():
            lst = prop.get("traits", [])
            lst.sort(key=lambda x: x["trait"] == f"{NS}:unbreakable")
        with open(path, "w") as f:
            json.dump(mat, f, indent=2, sort_keys=True)
            f.write("\n")
    if missing:
        sys.exit(f"missing materials or parts: {missing}")
    empty = [os.path.basename(f)[:-5] for f in glob.glob(os.path.join(MATS, "*.json"))
             if "silentgear:setting" in json.load(open(f))["properties"]
             and not json.load(open(f))["properties"]["silentgear:setting"].get("traits")]
    if JEWELRY_SKIPPED:
        print("setting traits left off (no effect on jewelry):", "; ".join(JEWELRY_SKIPPED))
    if empty:
        print("ring settings with no traits:", ", ".join(sorted(empty)))
    print(f"retired {len(RETIRED)} merged traits; {retire()} materials pointed at their replacements")
    print(f"tidied: {tidy()} traits dropped (covered by another trait on the part, useless where they sit, or trimmed)")
    print(len(TRAITS), "traits,", sum(len(v) for v in ASSIGN.values()), "assignments; compat mods:", sorted(mods))
    return sorted(mods)


if __name__ == "__main__":
    main()
