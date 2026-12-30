"""Part-only materials: handles (rods), bindings and cords, grips and linings, fletchings, coatings and tips
made from other mods' items. Run after add_metals.py; it writes material files and adds their names to the lang file.

Items that Silent Gear's own materials already accept (c:leathers, c:feathers, c:bones, c:strings) are left out,
so no item matches two materials.
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
NS = "silentcrossroads"


def write(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")


def op(kind, value):
    return {"operation": kind, "value": float(value)}


def traits(*pairs):
    return [{"conditions": [], "level": lvl, "trait": t if ":" in t else f"silentgear:{t}"} for t, lvl in pairs]


# ---- part templates
def rod(dur=0.1, atk=0.1, speed=0.0, *tr):
    p = {"durability": op("MULTIPLY_TOTAL", dur), "attack_damage": op("MULTIPLY_TOTAL", atk)}
    if speed:
        p["harvest_speed"] = op("MULTIPLY_TOTAL", speed)
    p["traits"] = traits(*tr)
    return p


def binding(repair=0.05, magic_armor=0.0, *tr):
    p = {"repair_efficiency": op("MULTIPLY_BASE", repair)}
    if magic_armor:
        p["magic_armor"] = op("ADD", magic_armor)
    p["traits"] = traits(*tr)
    return p


def cord(draw=0.1):
    return {"draw_speed": op("MULTIPLY_BASE", draw)}


def grip(atk_speed=0.15, speed=0.15, *tr):
    return {"attack_speed": op("ADD", atk_speed), "harvest_speed": op("MULTIPLY_BASE", speed),
            "repair_efficiency": op("MULTIPLY_BASE", 0.1), "traits": traits(*tr)}


def lining(magic_armor=0.0, *tr):
    p = {"traits": traits(*tr)}
    if magic_armor:
        p["magic_armor"] = op("ADD", magic_armor)
    return p


def fletching(speed, accuracy):
    return {"projectile_speed": float(speed), "projectile_accuracy": float(accuracy)}


def coating(armor_dur, toughness, rarity, *tr):
    return {"armor_durability": op("MULTIPLY_TOTAL", armor_dur), "armor_toughness": op("ADD", toughness),
            "rarity": op("ADD", rarity), "traits": traits(*tr)}


def setting(*tr):
    return {"traits": traits(*tr)}


def tip(dur, atk, *tr):
    return {"durability": op("ADD", dur), "attack_damage": op("ADD", atk), "traits": traits(*tr)}


# id: (name, colour, categories, items or #tag, {part: properties})
PARTS = {
    # ---- handles
    "treated_wood": ("Treated Wood", 0xFF8A5A32, ["organic", "wood", "basic"], "#c:rods/treated_wood",
                     {"rod": rod(0.15, 0.1, 0.0, ("flexible", 2), ("sturdy", 1))}),
    "plastic": ("Plastic", 0xFFE8E8E8, ["synthetic", "intermediate"],
                ["#c:rods/plastic", "#c:plastics", "industrialforegoing:plastic", "mekanism:hdpe_sheet",
                 "mekanism:hdpe_rod", "#c:plates/plastic"],
                {"rod": rod(0.15, 0.05, 0.1, ("flexible", 3), ("light", 1))}),
    "prismarine_rod": ("Prismarine Rod", 0xFF5AB8A8, ["gem", "intermediate"], "#c:rods/prismarine",
                       {"rod": rod(0.1, 0.1, 0.0, ("aquatic", 2))}),
    "netherite_rod": ("Netherite Rod", 0xFF4A3A3A, ["metal", "advanced"], "#c:rods/netherite",
                      {"rod": rod(0.35, 0.2, 0.1, ("fireproof", 1))}),
    "edelwood": ("Edelwood", 0xFF5A4030, ["organic", "wood", "intermediate"], ["forbidden_arcanus:edelwood_stick"],
                 {"rod": rod(0.1, 0.1, 0.0, ("lucky", 1), ("flexible", 2))}),
    "dark_stick": ("Dark Stick", 0xFF2A2030, ["organic", "wood", "intermediate"], ["evilcraft:dark_stick"],
                   {"rod": rod(0.1, 0.15, 0.0, ("cursed", 1), ("flexible", 1))}),
    "ender_dragonbone": ("Dragonbone", 0xFFE8E0D0, ["organic", "advanced"], ["pastel:dragonbone"],
                         {"rod": rod(0.3, 0.3, 0.1, ("flexible", 3), ("fireproof", 1))}),
    "koboleton_bone": ("Koboleton Bone", 0xFFD8C8A8, ["organic", "intermediate"], ["cataclysm:koboleton_bone"],
                       {"rod": rod(0.15, 0.15, 0.0, ("flexible", 2))}),
    "mithminite_handle": ("Mithminite Handle", 0xFFB04C80, ["metal", "endgame"], ["thaumadditions:mithminite_handle"],
                          {"rod": rod(0.4, 0.3, 0.2, ("renew", 1), ("stellar", 1))}),
    "ichorcloth_rod": ("Ichorcloth Rod", 0xFFF0C860, ["cloth", "endgame"], ["thaumaturge_tinkerer:ichorcloth_rod", "thaumaturgictinkerer:ichorcloth_rod", "thaumaturgetinker:ichorcloth_rod"],
                       {"rod": rod(0.35, 0.2, 0.2, ("renew", 1), ("light", 1))}),
    "dielectric_rod": ("Dielectric Rod", 0xFF5A7090, ["synthetic", "intermediate"], ["powah:dielectric_rod"],
                       {"rod": rod(0.1, 0.05, 0.1, ("accelerate", 1))}),

    # ---- bindings and bow strings
    "silk": ("Silk", 0xFFF8F4EC, ["organic", "fiber", "intermediate"], ["crittersandcompanions:silk"],
             {"grip": grip(0.15, 0.1), "binding": binding(0.1, 0.0, ("flexible", 2), ("light", 1)), "cord": cord(0.15)}),
    "golden_string": ("Golden String", 0xFFF0D050, ["organic", "fiber", "intermediate"], ["evilcraft:golden_string"],
                      {"binding": binding(0.05, 0.0, ("brilliant", 1), ("flexible", 2)), "cord": cord(0.15)}),
    "enchanted_string": ("Enchanted String", 0xFFC8A0F0, ["organic", "fiber", "intermediate"],
                         ["voidinspire:enchanted_string"],
                         {"binding": binding(0.05, 1.0, ("lucky", 1), ("flexible", 2)), "cord": cord(0.2)}),
    "hemp_fiber": ("Hemp Fiber", 0xFFB8A070, ["organic", "fiber", "basic"], ["immersiveengineering:hemp_fiber"],
                   {"binding": binding(0.1, 0.0, ("flexible", 2)), "cord": cord(0.1)}),
    "soulwoven_silk": ("Soulwoven Silk", 0xFFB070E0, ["organic", "fiber", "advanced"], ["malum:soulwoven_silk"],
                       {"grip": grip(0.2, 0.15), "binding": binding(0.1, 2.0, ("holy", 1), ("flexible", 3)), "cord": cord(0.2)}),
    "taint_fibre": ("Taint Fibre", 0xFF7A3A8A, ["organic", "fiber", "intermediate"],
                    ["thaumaturge:taint_fibre", "thaumictwilight:tainted_twilight_fibre"],
                    {"binding": binding(0.05, 1.0, ("cursed", 1), ("flexible", 2)), "cord": cord(0.15)}),
    "red_thread": ("Red Thread", 0xFFC83030, ["organic", "fiber", "intermediate"], ["twilightforest:red_thread"],
                   {"binding": binding(0.1, 0.0, ("lucky", 1), ("flexible", 2)), "cord": cord(0.15)}),
    "rope": ("Rope", 0xFFA88A5A, ["organic", "fiber", "basic"],
             ["#c:ropes", "quark:rope"],
             {"grip": grip(0.15, 0.1), "binding": binding(0.05, 0.0, ("sturdy", 1), ("flexible", 1)), "cord": cord(0.05)}),
    "wild_vines": ("Wild Vines", 0xFF4A8A3A, ["organic", "fiber", "basic"],
                   ["quark:cut_vine", "hexerei:willow_vines", "antarchy:creepvine", "antarchy:gorevine",
                    "antarchy:molting_vines", "antarchy:spiraling_vines"],
                   {"binding": binding(0.05, 0.0, ("organic", 1), ("flexible", 1)), "cord": cord(0.05)}),

    # ---- grips and armor linings
    # Epic Knights' Steel Chainmail (nine steel rings): a mail lining under the plates, tougher than cloth
    "steel_chainmail": ("Steel Chainmail", 0xFF6C6C6C, ["metal", "intermediate"], ["magistuarmory:steel_chainmail"],
                        {"lining": {"armor_toughness": op("ADD", 0.5), "armor_durability": op("ADD", 5.0),
                                    "traits": traits((f"{NS}:chainmail", 2))}}),
    "troll_leather": ("Troll Leather", 0xFF6A7A5A, ["organic", "cloth", "advanced"],
                      ["iceandfire:troll_leather_forest", "iceandfire:troll_leather_frost",
                       "iceandfire:troll_leather_mountain"],
                      {"binding": binding(0.1), "grip": grip(0.2, 0.15, ("flexible", 3), ("hard", 1)),
                       "lining": lining(0.0, ("flexible", 3), ("sturdy", 1))}),
    "hemp_fabric": ("Hemp Fabric", 0xFFC8B080, ["organic", "cloth", "basic"], ["immersiveengineering:hemp_fabric"],
                    {"binding": binding(0.05), "grip": grip(0.1, 0.1, ("flexible", 2)), "lining": lining(0.0, ("flexible", 2), ("light", 1))}),
    "bonded_leather": ("Bonded Leather", 0xFF905A3A, ["organic", "cloth", "basic"],
                       ["quark:bonded_leather", "quark:bonded_rabbit_hide"],
                       {"binding": binding(0.05), "grip": grip(0.15, 0.15, ("flexible", 3)), "lining": lining(0.0, ("flexible", 4))}),
    "ravager_hide": ("Ravager Hide", 0xFF5A4A40, ["organic", "cloth", "intermediate"],
                     ["quark:ravager_hide", "quark:bonded_ravager_hide"],
                     {"binding": binding(0.1), "grip": grip(0.2, 0.2, ("heavy", 1), ("flexible", 2)),
                      "lining": lining(0.0, ("bastion", 1), ("flexible", 2))}),
    "kangaroo_hide": ("Kangaroo Hide", 0xFFB07A4A, ["organic", "cloth", "basic"], ["alexsmobs:kangaroo_hide"],
                      {"binding": binding(0.05), "grip": grip(0.2, 0.1, ("flexible", 3)), "lining": lining(0.0, ("flexible", 3), ("light", 1))}),
    "werewolf_fur": ("Werewolf Fur", 0xFF5A4A3A, ["organic", "cloth", "intermediate"], ["evilcraft:werewolf_fur"],
                     {"grip": grip(0.15, 0.15, ("jagged", 1), ("flexible", 2)),
                      "lining": lining(0.0, ("snow_walker", 1), ("flexible", 3))}),
    "antlion_fur": ("Antlion Fur", 0xFFC8A870, ["organic", "cloth", "intermediate"], ["companions:antlion_fur"],
                    {"grip": grip(0.15, 0.1, ("heat_resistant", 1), ("flexible", 2)),
                     "lining": lining(0.0, ("flexible", 3), ("heat_resistant", 1))}),
    "zeith_fur": ("Zeith Fur", 0xFF7AD0F0, ["organic", "cloth", "advanced"], ["thaumadditions:zeith_fur"],
                  {"grip": grip(0.2, 0.15, ("snow_walker", 1), ("flexible", 3)),
                   "lining": lining(2.0, ("snow_walker", 1), ("flexible", 3))}),
    "thaumic_fabric": ("Thaumic Fabric", 0xFF8A70C8, ["cloth", "intermediate"],
                       ["thaumaturge:fabric", "hexerei:cloth", "hexerei:infused_fabric"],
                       {"binding": binding(0.05), "grip": grip(0.1, 0.1, ("flexible", 2)), "lining": lining(2.0, ("flexible", 2))}),
    "adaminite_fabric": ("Adaminite Fabric", 0xFFD8405A, ["cloth", "endgame"], ["thaumadditions:adaminite_fabric"],
                         {"binding": binding(0.2), "grip": grip(0.25, 0.2, ("renew", 1), ("flexible", 3)),
                          "lining": lining(4.0, ("renew", 1), ("flexible", 3))}),
    "mithminite_fabric": ("Mithminite Fabric", 0xFFB04C80, ["cloth", "endgame"],
                          ["thaumadditions:mithminite_fabric"],
                          {"binding": binding(0.2), "grip": grip(0.3, 0.25, ("renew", 2), ("flexible", 3)),
                           "lining": lining(6.0, ("renew", 2), ("flexible", 3))}),
    "enchanted_fabric": ("Enchanted Fabric", 0xFF9A70E0, ["cloth", "advanced"],
                         ["voidinspire:enchanted_thaumic_fabric", "voidinspire:enchanted_void_fabric"],
                         {"binding": binding(0.1), "grip": grip(0.2, 0.15, ("lucky", 1), ("flexible", 2)),
                          "lining": lining(3.0, ("void_ward", 1), ("flexible", 2))}),
    "ichor_cloth": ("Ichor Cloth", 0xFFF0C860, ["cloth", "endgame"],
                    ["thaumaturge_tinkerer:ichor_cloth", "thaumaturge_tinkerer:spellbinding_cloth", "thaumaturgictinkerer:ichor_cloth", "thaumaturgictinkerer:spell_cloth",
                     "thaumaturgetinker:ichor_cloth", "thaumaturgetinker:spell_cloth"],
                    {"binding": binding(0.15), "grip": grip(0.3, 0.25, ("renew", 1), ("flexible", 3)),
                     "lining": lining(6.0, ("renew", 1), ("light", 1))}),
    "disjunction_cloth": ("Disjunction Cloth", 0xFFB030D0, ["cloth", "advanced"],
                          ["thaumaturgicwonders:disjunction_cloth"],
                          {"binding": binding(0.1), "grip": grip(0.2, 0.15, ("cure_poison", 1), ("flexible", 2)),
                           "lining": lining(3.0, ("cure_poison", 1), ("flexible", 2))}),
    "emperors_cloth": ("Emperor's Cloth", 0xFFC8A040, ["cloth", "advanced"], ["twilightforest:emperors_cloth"],
                       {"binding": binding(0.1), "grip": grip(0.2, 0.15, ("brilliant", 1), ("flexible", 2)),
                        "lining": lining(2.0, ("brilliant", 1), ("flexible", 2))}),

    # ---- arrow fletching (feathers already tagged c:feathers stay with Silent Gear's feather)
    "amphithere_feather": ("Amphithere Feather", 0xFF60C890, ["organic", "advanced"], ["iceandfire:amphithere_feather"],
                           {"fletching": fletching(1.2, 1.1)}),
    "stymphalian_feather": ("Stymphalian Feather", 0xFFA8A090, ["organic", "advanced"],
                            ["iceandfire:stymphalian_bird_feather"], {"fletching": fletching(1.1, 1.2)}),

    # ---- coatings: scales over armor and tools
    "arcane_dragon_scale": ("Arcane Dragon Scale", 0xFF7A4AB0, ["organic", "advanced"],
                            ["forbidden_arcanus:dragon_scale", "forbidden_arcanus:golden_dragon_scale",
                             "forbidden_arcanus:silver_dragon_scale", "forbidden_arcanus:aquatic_dragon_scale"],
                            {"coating": coating(0.25, 2.0, 15, ("fireproof", 1), ("brilliant", 1))}),
    "ender_dragon_scale": ("Ender Dragon Scale", 0xFF3A2A50, ["organic", "endgame"], ["quark:dragon_scale"],
                           {"coating": coating(0.35, 3.0, 25, ("void_ward", 1), ("fireproof", 1))}),
    "sea_serpent_scale": ("Sea Serpent Scale", 0xFF3A8AB0, ["organic", "advanced"],
                          [f"iceandfire:sea_serpent_scales_{c}" for c in
                           ("blue", "bronze", "deepblue", "green", "purple", "red", "teal")],
                          {"grip": grip(0.2, 0.15), "coating": coating(0.2, 2.0, 15, ("aquatic", 2), ("swift_swim", 1))}),
    "shiny_scale": ("Shiny Scale", 0xFFE0E8F0, ["organic", "intermediate"], ["iceandfire:shiny_scales"],
                    {"coating": coating(0.1, 1.0, 10, ("lustrous", 1))}),
    "great_naga_scale": ("Great Naga Scale", 0xFF3A7A3A, ["organic", "advanced"], ["thaumictwilight:great_naga_scale"],
                         {"grip": grip(0.2, 0.15), "coating": coating(0.25, 2.5, 15, ("sturdy", 2))}),
    "lizzy_scale": ("Lizzy Scale", 0xFF4A98C0, ["organic", "intermediate"], ["knightquest:lizzy_scale"],
                    {"coating": coating(0.15, 1.0, 10, ("flexible", 1))}),
    "monarch_scale": ("Monarch Scale", 0xFF8A3A3A, ["organic", "endgame"],
                      ["antarchy:king_scale", "antarchy:queen_scale"],
                      {"coating": coating(0.3, 3.0, 20, ("bastion", 1), ("hard", 1))}),
    "nightmare_scale": ("Nightmare Scale", 0xFF2A1A3A, ["organic", "endgame"], ["antarchy:nightmare_scale"],
                        {"coating": coating(0.3, 3.0, 20, ("cursed", 1), ("void_ward", 1))}),
    "elderscale": ("Elderscale", 0xFF5A7A8A, ["organic", "advanced"], ["starcatcher:elderscale"],
                   {"coating": coating(0.2, 2.0, 15, ("aquatic", 1), ("sturdy", 1))}),
    "soulscale": ("Soulscale", 0xFF5AD0E0, ["organic", "advanced"], ["tide:soulscale"],
                  {"coating": coating(0.2, 1.5, 15, ("holy", 1), ("light", 1))}),

    # ---- Draconic Evolution's chaos shard, the ingredient of Draconic Additions' Chaos Heart
    "chaos_shard": ("Chaos Shard", 0xFF5A0A18, ["gem", "endgame"], ["draconicevolution:chaos_shard"],
                    {"tip": tip(400, 3.0, ("mighty", 1)),
                     "coating": coating(0.4, 4.0, 30, ("void_ward", 1), ("mighty", 1))}),

    # ---- tips: teeth, claws and fangs
    "thrasher_tooth": ("Thrasher Tooth", 0xFFE8E0D0, ["organic", "intermediate"], ["upgrade_aquatic:thrasher_tooth"],
                      {"tip": tip(60, 1.0, ("jagged", 1))}),
    "karkinos_claw": ("Karkinos Claw", 0xFFC84A3A, ["organic", "advanced"], ["hybrid_aquatic:karkinos_claw"],
                      {"tip": tip(120, 1.5, ("crushing", 1))}),
    "lava_crab_claw": ("Lava Crab Claw", 0xFFE0602A, ["organic", "intermediate"], ["starcatcher:lava_crab_claw"],
                       {"tip": tip(80, 1.0, ("fiery", 1))}),
    "basilisk_fang": ("Basilisk Fang", 0xFF4A8A3A, ["organic", "advanced"], ["antarchy:basilisk_fang"],
                      {"tip": tip(100, 1.5, ("venom", 2))}),
    "mantis_claw": ("Mantis Claw", 0xFF6AB04A, ["organic", "advanced"], ["antarchy:mantis_claw"],
                    {"tip": tip(100, 2.0, ("jagged", 2))}),
    "kraken_tooth": ("Kraken Tooth", 0xFF3A6A8A, ["organic", "endgame"], ["antarchy:kraken_tooth"],
                     {"tip": tip(160, 2.5, ("aquatic", 1), ("jagged", 1))}),
    "worm_tooth": ("Worm Tooth", 0xFFC8B090, ["organic", "intermediate"], ["antarchy:worm_tooth"],
                   {"tip": tip(70, 1.0, ("chipping", 1))}),
    "naga_fang": ("Naga Fang", 0xFFC8B890, ["organic", "advanced"], ["mowziesmobs:naga_fang"],
                  {"tip": tip(100, 1.5, ("venom", 1))}),

    # ======== 0.17: Supplementaries
    "supplementaries_flax": ("Flax Fibre", 0xFF477043, ["organic", "fiber", "basic"], ["supplementaries:flax"],
                             {"binding": binding(0.05, 0.0), "cord": cord(0.1)}),

    # ======== 0.17: Avaritia
    "blaze_cube": ("Blaze Cube", 0xFFF0A030, ["organic", "advanced"], ["avaritia:blaze_cube"],
                   {"tip": tip(300, 2.0, ("fiery", 2))}),
    "endest_pearl": ("Endest Pearl", 0xFF2A6A5A, ["gem", "endgame"], ["avaritia:endest_pearl"],
                     {"tip": tip(340, 2.0, ("reach", 1)), "setting": setting(("void_ward", 1))}),
    "diamond_lattice": ("Diamond Lattice", 0xFF8AF0F0, ["gem", "endgame"], ["avaritia:diamond_lattice"],
                        {"tip": tip(360, 2.2, ("lustrous", 2)), "coating": coating(0.25, 3.0, 25, ("lustrous", 1))}),
    "infinity_catalyst": ("Infinity Catalyst", 0xFFE8D0F8, ["gem", "endgame"], ["avaritia:infinity_catalyst"],
                          {"coating": coating(0.5, 5.0, 60, ("mighty", 1))}),

    # ======== 0.17: Mowzie's Mobs, Book of Dragons, Flux Networks, Solar Flux Reborn
    "ice_crystal": ("Ice Crystal", 0xFFA8E8F8, ["gem", "endgame"], ["mowziesmobs:ice_crystal"],
                    {"tip": tip(320, 2.0, ("chilled", 2))}),
    "luminous_jelly": ("Luminous Jelly", 0xFF8BB748, ["organic", "intermediate"], ["mowziesmobs:glowing_jelly"],
                       {"lining": lining(1.0), "binding": binding(0.1, 0.0, ("flexible", 2))}),
    "elokosa_paw": ("Elokosa Paw", 0xFF5A5A70, ["organic", "advanced"],
                    ["mowziesmobs:elokosa_paw", "mowziesmobs:elokosa_paw_full", "mowziesmobs:elokosa_paw_gibbous",
                     "mowziesmobs:elokosa_paw_half", "mowziesmobs:elokosa_paw_crescent", "mowziesmobs:elokosa_paw_new"],
                    {"tip": tip(120, 1.8, ("jagged", 1))}),
    "bluff_rod": ("Bluff Rod", 0xFF5F3E30, ["organic", "advanced"], ["mowziesmobs:bluff_rod"],
                  {"rod": rod(0.2, 0.2, 0.1, ("flexible", 2))}),
    # Book of Dragons: one coating per dragon's scales, staged by how hard the dragon is to find and tame
    "terrible_terror_scale": ("Terrible Terror Scales", 0xFF6AA040, ["organic", "basic"], ["bookofdragons:terrible_terror_scales"],
                              {"coating": coating(0.1, 1.0, 8, ("light", 1))}),
    "hobgobbler_scale": ("Hobgobbler Scales", 0xFFB08A50, ["organic", "basic"], ["bookofdragons:hobgobbler_scales"],
                         {"coating": coating(0.1, 1.0, 8, ("lucky", 1))}),
    "gronckle_scale": ("Gronckle Scales", 0xFF8A7A5A, ["organic", "intermediate"], ["bookofdragons:gronckle_scales"],
                       {"coating": coating(0.2, 2.0, 12, ("sturdy", 2))}),
    "deadly_nadder_scale": ("Deadly Nadder Scales", 0xFF3A8AC8, ["organic", "intermediate"],
                            ["bookofdragons:deadlynadder_scales"], {"coating": coating(0.2, 2.0, 12, ("jagged", 2))}),
    "speed_stinger_scale": ("Speed Stinger Scales", 0xFFD8C040, ["organic", "intermediate"],
                            ["bookofdragons:speed_stinger_scales"], {"coating": coating(0.15, 1.5, 12, ("light", 2))}),
    "whispering_death_scale": ("Whispering Death Scales", 0xFFD8D0B8, ["organic", "intermediate"],
                               ["bookofdragons:whisperingdeath_scales"], {"coating": coating(0.2, 2.0, 12, ("crushing", 2))}),
    "hideous_zippleback_scale": ("Hideous Zippleback Scales", 0xFF4A8A3A, ["organic", "intermediate"],
                                 ["bookofdragons:hideouszippleback_scales"], {"coating": coating(0.2, 2.0, 12, ("venom", 2))}),
    "monstrous_nightmare_scale": ("Monstrous Nightmare Scales", 0xFFB83A2A, ["organic", "advanced"],
                                  ["bookofdragons:monstrousnightmare_scales"],
                                  {"coating": coating(0.25, 2.5, 18, ("flame_ward", 1), ("fiery", 2))}),
    "skrill_scale": ("Skrill Scales", 0xFF7A5AB8, ["organic", "advanced"], ["bookofdragons:skrill_scales"],
                     {"coating": coating(0.25, 2.5, 18, ("accelerate", 2))}),
    "night_fury_scale": ("Night Fury Scales", 0xFF22222E, ["organic", "advanced"], ["bookofdragons:nightfury_scales"],
                         {"coating": coating(0.25, 2.5, 18, ("kitty_vision", 1), ("light", 2))}),
    # Book of Dragons 1.4.3: the Light Fury, the Night Fury's white cousin
    "light_fury_scale": ("Light Fury Scales", 0xFFE6E4DA, ["organic", "advanced"], ["bookofdragons:lightfury_scales"],
                         {"coating": coating(0.25, 2.5, 18, ("light", 2), ("fiery", 1))}),
    "fireproof_scalemail": ("Fireproof Scalemail", 0xFFA84A2A, ["organic", "cloth", "advanced"],
                            ["bookofdragons:fireproof_scalemail"],
                            {"lining": lining(0.0, ("flame_ward", 1), ("heat_resistant", 2)),
                             "coating": coating(0.3, 3.0, 20, ("fireproof", 1), ("flame_ward", 1))}),
    "flux_dust": ("Flux Dust", 0xFFC83030, ["synthetic", "intermediate"], ["fluxnetworks:flux_dust"],
                  {"tip": tip(90, 0.8, ("accelerate", 1))}),
    # Solar Flux cells in three steps, so cells I and II work too: I-II early, III-IV mid, V-VI late
    "basic_photovoltaic_cell": ("Basic Photovoltaic Cell", 0xFF3A5A7A, ["synthetic", "intermediate"],
                                ["solarflux:photovoltaic_cell_1", "solarflux:photovoltaic_cell_2"],
                                {"tip": tip(60, 0.5), "coating": coating(0.1, 1.0, 10)}),
    "photovoltaic_cell": ("Photovoltaic Cell", 0xFF2A4A8A, ["synthetic", "advanced"],
                          ["solarflux:photovoltaic_cell_3", "solarflux:photovoltaic_cell_4"],
                          {"tip": tip(100, 0.8), "coating": coating(0.15, 1.5, 15)}),
    "elite_photovoltaic_cell": ("Elite Photovoltaic Cell", 0xFF7A8A1A, ["synthetic", "endgame"],
                                ["solarflux:photovoltaic_cell_5", "solarflux:photovoltaic_cell_6"],
                                {"tip": tip(160, 1.2), "coating": coating(0.2, 2.0, 20)}),

    # ======== 0.11: Ice and Fire, Cataclysm and Twilight Forest drops, and the pack rescan
    # ---- handles
    "dragonbone": ("Dragon Bone", 0xFFE6D8B8, ["organic", "advanced"], ["iceandfire:dragonbone"],
                   {"rod": rod(0.3, 0.3, 0.1)}),
    "witherbone": ("Witherbone", 0xFF3A3A3A, ["organic", "intermediate"], ["iceandfire:witherbone"],
                   {"rod": rod(0.15, 0.2, 0.0)}),
    "blazing_bone": ("Blazing Bone", 0xFFF08A30, ["organic", "advanced"], ["cataclysm:blazing_bone"],
                     {"rod": rod(0.25, 0.25, 0.1)}),
    "werewolf_bone": ("Werewolf Bone", 0xFFB8A890, ["organic", "intermediate"], ["evilcraft:werewolf_bone"],
                      {"rod": rod(0.15, 0.15, 0.0)}),
    "cuttlebone": ("Cuttlebone", 0xFFF0ECE0, ["organic", "basic"], ["hybrid_aquatic:cuttlebone"],
                   {"rod": rod(0.05, 0.05, 0.1)}),

    # ---- dragon scales, one coating per element (the four colours of each element count the same)
    "fire_dragonscale": ("Fire Dragon Scales", 0xFFB03A28, ["organic", "advanced"], "#iceandfire:scales/dragon/fire",
                         {"coating": coating(0.3, 3.0, 20)}),
    "ice_dragonscale": ("Ice Dragon Scales", 0xFF8AC8E8, ["organic", "advanced"], "#iceandfire:scales/dragon/ice",
                        {"coating": coating(0.3, 3.0, 20)}),
    "lightning_dragonscale": ("Lightning Dragon Scales", 0xFF7A4AC0, ["organic", "advanced"],
                              "#iceandfire:scales/dragon/lightning", {"coating": coating(0.3, 3.0, 20)}),

    # ---- more coatings
    "deathworm_chitin": ("Deathworm Chitin", 0xFFD8C080, ["organic", "intermediate"],
                         ["iceandfire:deathworm_chitin_yellow", "iceandfire:deathworm_chitin_white",
                          "iceandfire:deathworm_chitin_red"], {"coating": coating(0.2, 1.5, 12)}),
    "essence_of_the_storm": ("Essence of the Storm", 0xFF5A8AE0, ["organic", "endgame"],
                             ["cataclysm:essence_of_the_storm"], {"coating": coating(0.35, 3.0, 25)}),
    "amethyst_crab_shell": ("Amethyst Crab Shell", 0xFF9A6AD0, ["organic", "intermediate"],
                            ["cataclysm:amethyst_crab_shell"], {"coating": coating(0.2, 2.0, 15)}),
    "crystallized_coral": ("Crystallized Coral", 0xFFE07A8A, ["gem", "intermediate"],
                           ["cataclysm:crystallized_coral_fragments", "cataclysm:crystallized_coral"],
                           {"coating": coating(0.15, 1.5, 12)}),
    "fiery_blood": ("Fiery Blood", 0xFFC8201A, ["organic", "advanced"], ["twilightforest:fiery_blood"],
                    {"coating": coating(0.3, 2.5, 20)}),
    "armor_shard": ("Knightmetal Shard", 0xFFB8C0A8, ["metal", "intermediate"], ["twilightforest:armor_shard"],
                    {"coating": coating(0.2, 2.0, 12)}),
    "insect_chitin": ("Insect Chitin", 0xFF5A4A2A, ["organic", "intermediate"], ["antarchy:chitin"],
                      {"coating": coating(0.2, 1.5, 12)}),
    "crab_shell": ("Crab Shell", 0xFFD0603A, ["organic", "basic"], ["quark:crab_shell"],
                   {"coating": coating(0.1, 1.0, 8)}),

    # ---- tips
    "hydra_fang": ("Hydra Fang", 0xFF6A9A4A, ["organic", "advanced"], ["iceandfire:hydra_fang"],
                   {"tip": tip(120, 2.0)}),
    "sea_serpent_fang": ("Sea Serpent Fang", 0xFFD8E8E0, ["organic", "advanced"], ["iceandfire:sea_serpent_fang"],
                         {"tip": tip(110, 2.0)}),
    "dread_shard": ("Dread Shard", 0xFF4AB8D8, ["gem", "advanced"], ["iceandfire:dread_shard"],
                    {"tip": tip(140, 2.5)}),
    "chitin_claw": ("Chitin Claw", 0xFFB04A35, ["organic", "advanced"], ["cataclysm:chitin_claw"],
                    {"tip": tip(110, 1.5)}),
    "void_jaw": ("Void Jaw", 0xFF7A3AD8, ["organic", "advanced"], ["cataclysm:void_jaw"],
                 {"tip": tip(120, 2.0)}),
    "lionfish_spike": ("Lionfish Spike", 0xFF5A90A8, ["organic", "intermediate"], ["cataclysm:lionfish_spike"],
                       {"tip": tip(60, 1.0)}),
    "dying_ember": ("Dying Ember", 0xFFE0602A, ["organic", "advanced"], ["cataclysm:dying_ember"],
                    {"tip": tip(100, 1.5)}),
    "borer_essence": ("Borer Essence", 0xFF8A6A4A, ["organic", "intermediate"], ["twilightforest:borer_essence"],
                      {"tip": tip(80, 1.0)}),
    "hercules_horn": ("Hercules Horn", 0xFF3A2A1A, ["organic", "advanced"], ["antarchy:hercules_horn"],
                      {"tip": tip(150, 2.5)}),
    "wilden_horn": ("Wilden Horn", 0xFFA88A6A, ["organic", "intermediate"],
                    ["ars_nouveau:wilden_horn", "ars_nouveau:wilden_spike"], {"tip": tip(80, 1.5)}),
    "shark_tooth": ("Shark Tooth", 0xFFF0ECE0, ["organic", "basic"], ["hybrid_aquatic:shark_tooth", "alexsmobs:shark_tooth"],
                    {"tip": tip(50, 1.0)}),
    "crab_claw": ("Crab Claw", 0xFFD0503A, ["organic", "basic"],
                  [f"hybrid_aquatic:{c}_claw" for c in ("coconut_crab", "dungeness_crab", "fiddler_crab", "flower_crab",
                                                        "ghost_crab", "lightfoot_crab", "lobster", "spider_crab",
                                                        "vampire_crab", "yeti_crab")] + ["friendsandfoes:crab_claw"],
                  {"tip": tip(50, 0.5)}),
    "dark_spike": ("Dark Spike", 0xFF3A2A3A, ["organic", "intermediate"], ["evilcraft:dark_spike"],
                   {"tip": tip(70, 1.5)}),

    # ---- gem settings for rings and bracelets: boss eyes, tears and cores
    "siren_tear": ("Siren Tear", 0xFF8AE0E8, ["gem", "advanced"], ["iceandfire:siren_tear"], {"setting": setting()}),
    "cockatrice_eye": ("Cockatrice Eye", 0xFFD8B83A, ["gem", "advanced"], ["iceandfire:cockatrice_eye"],
                       {"setting": setting(), "tip": tip(100, 1.5)}),
    "lacrima": ("Lacrima", 0xFF6AC8E0, ["gem", "intermediate"], ["cataclysm:lacrima"], {"setting": setting()}),
    "void_core": ("Void Core", 0xFF4A2A7A, ["gem", "endgame"], ["cataclysm:void_core"], {"setting": setting(), "coating": coating(0.3, 3.0, 20)}),
    "lava_power_cell": ("Lava Power Cell", 0xFFE0502A, ["gem", "endgame"], ["cataclysm:lava_power_cell"],
                        {"setting": setting()}),
    "fiery_tears": ("Fiery Tears", 0xFFF07A2A, ["gem", "advanced"], ["twilightforest:fiery_tears"],
                    {"setting": setting(), "tip": tip(120, 2.0)}),
    "exanimate_essence": ("Exanimate Essence", 0xFFB8C8A0, ["gem", "intermediate"],
                          ["twilightforest:exanimate_essence"], {"setting": setting(), "tip": tip(90, 1.5)}),

    # ======== 0.14: Aether, Undergarden, Botania, Embers, Iron's Spells, Apotheosis, Deeper and Darker,
    # Bumblezone, Oritech, Mekanism, Create and Ars Nouveau
    # ---- handles
    "livingwood_twig": ("Livingwood Twig", 0xFF8A6A3A, ["organic", "wood", "basic"], ["botania:livingwood_twig"],
                        {"rod": rod(0.1, 0.1, 0.05)}),
    "dreamwood_twig": ("Dreamwood Twig", 0xFF6AB0C8, ["organic", "wood", "intermediate"], ["botania:dreamwood_twig"],
                       {"rod": rod(0.2, 0.2, 0.1)}),
    "frozen_bone": ("Frozen Bone", 0xFFB8E0F0, ["organic", "intermediate"], ["irons_spellbooks:frozen_bone"],
                    {"rod": rod(0.15, 0.15, 0.05)}),
    "sculk_bone": ("Sculk Bone", 0xFF1A4A5A, ["organic", "intermediate"], ["deeperdarker:sculk_bone"],
                   {"rod": rod(0.2, 0.2, 0.05)}),

    # ---- bindings and bow strings
    "mana_string": ("Mana String", 0xFF8AD8F0, ["organic", "fiber", "intermediate"], ["botania:mana_string"],
                    {"binding": binding(0.1, 1.0), "cord": cord(0.2)}),
    "mithril_weave": ("Mithril Weave", 0xFFB8D8E8, ["cloth", "fiber", "advanced"], ["irons_spellbooks:mithril_weave"],
                      {"grip": grip(0.2, 0.15), "binding": binding(0.15, 3.0), "cord": cord(0.25)}),
    "carbon_fibre": ("Carbon Fibre", 0xFF2A2A2A, ["synthetic", "fiber", "advanced"], ["oritech:carbon_fibre_strands"],
                     {"binding": binding(0.15, 0.0), "cord": cord(0.25)}),

    # ---- grips and linings
    "manaweave_cloth": ("Manaweave Cloth", 0xFF5AA8E8, ["cloth", "intermediate"], ["botania:manaweave_cloth"],
                        {"binding": binding(0.1), "grip": grip(0.15, 0.15), "lining": lining(3.0)}),
    "magic_cloth": ("Magic Cloth", 0xFF9AB0E8, ["cloth", "intermediate"], ["irons_spellbooks:magic_cloth"],
                    {"binding": binding(0.1), "grip": grip(0.15, 0.15), "lining": lining(3.0)}),
    "ashen_fabric": ("Ashen Fabric", 0xFF5A5050, ["cloth", "intermediate"], ["embers:ashen_fabric"],
                     {"binding": binding(0.1), "grip": grip(0.15, 0.1), "lining": lining(1.0)}),
    "timeworn_fabric": ("Timeworn Fabric", 0xFFA89070, ["cloth", "advanced"], ["apotheosis:timeworn_fabric"],
                        {"binding": binding(0.1), "grip": grip(0.2, 0.15), "lining": lining(2.0)}),

    # ---- coatings
    "aerogel": ("Aerogel", 0xFFB8D0F0, ["gem", "intermediate"], ["aether:aerogel"], {"coating": coating(0.2, 2.0, 12)}),
    "permafrost_shard": ("Permafrost Shard", 0xFF8AC8F0, ["gem", "intermediate"], ["irons_spellbooks:permafrost_shard",
                                                                                        "born_in_chaos_v1:permafrost_shard"],
                         {"coating": coating(0.2, 2.0, 15)}),
    "resonarium": ("Resonarium", 0xFF3A5A8A, ["metal", "intermediate"], ["deeperdarker:resonarium_plate"],
                   {"coating": coating(0.2, 2.0, 15)}),
    "warden_carapace": ("Warden Carapace", 0xFF1A3A4A, ["organic", "endgame"], ["deeperdarker:warden_carapace"],
                        {"coating": coating(0.35, 3.5, 25)}),
    "honey_crystal": ("Honey Crystal", 0xFFF0B83A, ["gem", "basic"], ["the_bumblezone:honey_crystal_shards"],
                      {"coating": coating(0.1, 1.0, 8)}),
    "infused_alloy": ("Infused Alloy", 0xFFE04A3A, ["metal", "basic"], ["mekanism:alloy_infused"],
                      {"coating": coating(0.1, 1.0, 8)}),
    "reinforced_alloy": ("Reinforced Alloy", 0xFF5AB8E8, ["metal", "intermediate"], ["mekanism:alloy_reinforced"],
                         {"coating": coating(0.2, 2.0, 12)}),
    "atomic_alloy": ("Atomic Alloy", 0xFFA05AD8, ["metal", "advanced"], ["mekanism:alloy_atomic"],
                     {"coating": coating(0.3, 3.0, 20)}),
    "rose_quartz": ("Rose Quartz", 0xFFE87A8A, ["gem", "intermediate"], ["create:polished_rose_quartz"],
                    {"coating": coating(0.15, 1.5, 12), "setting": setting()}),

    # ---- tips
    "icy_fang": ("Icy Fang", 0xFFC8E8F8, ["organic", "intermediate"], ["irons_spellbooks:icy_fang"],
                 {"tip": tip(90, 1.5)}),
    "sculk_jaw": ("Sculk Jaw", 0xFF1A4A5A, ["organic", "intermediate"], ["deeperdarker:sculk_jaw"],
                  {"tip": tip(100, 1.5)}),
    "reinforced_echo_shard": ("Reinforced Echo Shard", 0xFF0A3A4A, ["gem", "endgame"],
                              ["deeperdarker:reinforced_echo_shard"], {"tip": tip(160, 2.5)}),
    "bee_stinger": ("Bee Stinger", 0xFF3A3A2A, ["organic", "basic"], ["the_bumblezone:bee_stinger"],
                    {"tip": tip(40, 1.0)}),

    # ---- jewelry settings
    "ambrosium": ("Ambrosium", 0xFFF0E85A, ["gem", "basic"], ["aether:ambrosium_shard"], {"setting": setting()}),
    "pixie_dust": ("Pixie Dust", 0xFFF0A0D8, ["gem", "intermediate"], ["botania:pixie_dust"], {"setting": setting(), "coating": coating(0.15, 1.5, 12)}),
    "gaia_spirit": ("Gaia Spirit", 0xFFE8E8F8, ["gem", "endgame"], ["botania:life_essence"], {"setting": setting(), "tip": tip(180, 3.0)}),
    "ember_crystal": ("Ember Crystal", 0xFFF08A3A, ["gem", "intermediate"], ["embers:ember_crystal"],
                      {"setting": setting(), "tip": tip(90, 1.5)}),
    "inflictor_gem": ("Inflictor Gem", 0xFF8A2A3A, ["gem", "advanced"],
                      ["embers:inflictor_gem", "embers:inflictor_gem_charged"], {"setting": setting(), "coating": coating(0.25, 2.5, 18)}),
    "arcane_essence": ("Arcane Essence", 0xFF5AA8F0, ["gem", "basic"], ["irons_spellbooks:arcane_essence"],
                       {"setting": setting()}),
    "divine_soulshard": ("Divine Soulshard", 0xFFF0E8A0, ["gem", "advanced"], ["irons_spellbooks:divine_soulshard"],
                         {"setting": setting()}),
    "cinder_essence": ("Cinder Essence", 0xFFE85A2A, ["gem", "advanced"], ["irons_spellbooks:cinder_essence"],
                       {"setting": setting()}),
    "energized_core": ("Energized Core", 0xFFC87A5E, ["gem", "advanced"], ["irons_spellbooks:energized_core"],
                       {"setting": setting()}),
    "phylactery_shard": ("Phylactery Shard", 0xFF8A1A2A, ["gem", "endgame"],
                         ["irons_spellbooks:dead_king_phylactery_shard"], {"setting": setting()}),
    "gem_dust": ("Gem Dust", 0xFFD8B8F0, ["gem", "intermediate"], ["apotheosis:gem_dust"], {"setting": setting()}),
    "soul_crystal": ("Soul Crystal", 0xFF5AE8E8, ["gem", "endgame"], ["deeperdarker:soul_crystal"],
                     {"setting": setting(), "tip": tip(140, 2.0)}),
    "glistering_honey_crystal": ("Glistering Honey Crystal", 0xFFF0C84A, ["gem", "intermediate"],
                                 ["the_bumblezone:glistering_honey_crystal"], {"setting": setting()}),
    "essence_of_the_bees": ("Essence of the Bees", 0xFFF0D85A, ["gem", "advanced"],
                            ["the_bumblezone:essence_of_the_bees"], {"setting": setting()}),
    "overcharged_crystal": ("Overcharged Crystal", 0xFF5AF0F0, ["gem", "endgame"], ["oritech:overcharged_crystal"],
                            {"setting": setting()}),
    "teleportation_core": ("Teleportation Core", 0xFF3A2A5A, ["gem", "advanced"], ["mekanism:teleportation_core"],
                           {"setting": setting()}),
    **{f"{e}_essence": (f"{e.title()} Essence", c, ["gem", "intermediate"], [f"ars_nouveau:{e}_essence"],
                        {"setting": setting()})
       for e, c in (("fire", 0xFFE85A2A), ("water", 0xFF3A8AE8), ("earth", 0xFF5AA83A), ("air", 0xFFE8E8A0),
                    ("abjuration", 0xFFE8A0D8), ("conjuration", 0xFF5AD8E8), ("manipulation", 0xFFE8A03A))},
}

# 0.18: materials found in a check of every supported mod (tools/compat_018.py)
import compat_018  # noqa: E402

_new = compat_018.parts(tip, coating, setting, binding, cord, grip, lining, fletching)
assert not set(_new) & set(PARTS), set(_new) & set(PARTS)
_ported = set(__import__("re").findall(r'^\s*"([a-z0-9_]+)": \("', open(os.path.join(os.path.dirname(__file__), "port_materials.py")).read(), __import__("re").M))
assert not set(_new) & _ported, set(_new) & _ported
PARTS.update(_new)

# 0.35: more crafting items, Malum spirits and Thaumaturge primal crystals (tools/compat_035.py)
import compat_035  # noqa: E402

_new = compat_035.parts(tip, coating, setting, binding, cord, grip, lining, fletching, rod, op)
assert not set(_new) & set(PARTS), set(_new) & set(PARTS)
assert not set(_new) & _ported, set(_new) & _ported
PARTS.update(_new)


def main():
    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    for mid, (name, color, cats, source, parts) in PARTS.items():
        if isinstance(source, str):
            ingredient = {"tag": source[1:]}
        else:
            tag = f"{NS}:materials/{mid}"
            write(f"data/{NS}/tags/item/materials/{mid}.json",
                  {"replace": False, "values": [{"id": i, "required": False} for i in source]})
            ingredient = {"tag": tag}
        write(f"data/{NS}/silentgear_materials/{mid}.json", {
            "type": "silentgear:simple",
            "parent": "silentgear:empty",
            "crafting": {"can_salvage": True, "categories": cats, "gear_type_blacklist": [],
                         "ingredient": ingredient, "part_substitutes": {}},
            "display": {"color": "#%08X" % color,
                        "main_texture_type": "HIGH_CONTRAST" if "metal" in cats else "LOW_CONTRAST",
                        "name": {"translate": f"material.{NS}.{mid}"}, "name_prefix": ""},
            "properties": {f"silentgear:{p}": v for p, v in parts.items()},
        })
        lang[f"material.{NS}.{mid}"] = name
    write(f"assets/{NS}/lang/en_us.json", lang)
    print(len(PARTS), "part materials")


main()
