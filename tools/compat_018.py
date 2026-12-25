"""0.18: materials found by checking every supported mod for items that make sense as Silent Gear materials and
had none yet. Each entry is balanced to the middle of its stage, like the rest of the generated materials:
tips E (70, 1.0), M (120, 1.5), L (330, 2.0), X (550, 2.5); coatings M (0.2, 2.0, 15), L (0.3, 4.0, 25),
X (0.5, 6.0, 40); bindings and linings carry traits and a little repair; bow strings 0.2 to 0.25; fletchings 1.1 to 1.25.
Main materials (metals and gems) go through add_metals.py's ladder like every other metal.

Item ids and colors come from the mods' jars (lang keys and item textures).
"""

# ---------------------------------------------------------------- part materials
# id: (name, color, categories, items, stage, {part: (kind, stats...)}, {part: [traits]})
TIP = {"E": (70, 1.0), "M": (120, 1.5), "L": (330, 2.0), "X": (550, 2.5)}
COAT = {"E": (0.1, 1.0, 10), "M": (0.2, 2.0, 15), "L": (0.3, 4.0, 25), "X": (0.5, 6.0, 40)}
BIND = {"E": 0.05, "M": 0.1, "L": 0.15, "X": 0.2}

P = {
    # Botania
    "mana_pearl": ("Mana Pearl", 0xFF09A6B3, ["gem", "advanced"], ["botania:mana_pearl"], "M",
                   {"setting": ["lucky", "sc:ambrosial"], "tip": ["sc:mana_mend", "lustrous"]}),
    "red_string": ("Red String", 0xFFA10A0A, ["fiber", "advanced"], ["botania:red_string"], "M",
                   {"binding": ["flexible", "reach"], "cord": []}),
    "spell_cloth": ("Spellbinding Cloth", 0xFF848484, ["cloth", "advanced"], ["botania:spell_cloth"], "M",
                    {"grip": ["sc:enchanted_weave"], "lining": ["sc:chant_ward", "sc:enchanted_weave"], "binding": ["sc:enchanted_weave"]}),
    # Forbidden Arcanus
    "enchanted_soul": ("Enchanted Soul", 0xFF944871, ["organic", "advanced"], ["forbidden_arcanus:enchanted_soul"], "M",
                       {"setting": ["sc:aureal_focus", "lucky"], "tip": ["sc:soul_leech", "sc:aureal_gilding"]}),
    "xpetrified_orb": ("Xpetrified Orb", 0xFF8CC15F, ["gem", "advanced"], ["forbidden_arcanus:xpetrified_orb"], "M",
                       {"setting": ["lucky", "sc:gilded"], "coating": ["sc:experience_mend", "bastion"]}),
    # EvilCraft
    "hardened_blood_shard": ("Hardened Blood Shard", 0xFF5A1A10, ["gem", "intermediate"],
                             ["evilcraft:hardened_blood_shard"], "M",
                             {"tip": ["sc:blood_thirst", "sc:serrated"], "setting": ["sc:ward_shell", "mighty"]}),
    "corrupted_tear": ("Corrupted Tear", 0xFFB67A7C, ["organic", "endgame"], ["evilcraft:corrupted_tear"], "L",
                       {"setting": ["cursed", "sc:shade", "mighty"], "coating": ["sc:chant_ward", "bastion", "cursed"]}),
    "vengeance_essence": ("Vengeance Essence", 0xFF834877, ["organic", "advanced"],
                          ["evilcraft:vengeance_essence", "evilcraft:vengeance_essence_materialized"], "M",
                          {"tip": ["sc:vengeance_bane", "sc:wicked"]}),
    "poison_sac": ("Poison Sac", 0xFF6A8E6A, ["organic", "basic"], ["evilcraft:poison_sac"], "E",
                   {"tip": ["venom", "sc:venomous"]}),
    # Thaumaturge add-ons
    "ichor": ("Ichor", 0xFF9A4923, ["organic", "endgame"], ["thaumaturge_tinkerer:ichor", "thaumaturgictinkerer:ichor", "thaumaturgetinker:ichor"], "L",
              {"coating": ["sc:ichor_flow", "renew", "bastion"], "tip": ["sc:ichor_flow", "sharp"]}),
    "celestial_pearl": ("Celestial Pearl", 0xFF2F7494, ["gem", "endgame"], ["thaumaturge_tinkerer:sky_pearl", "thaumaturgictinkerer:sky_pearl", "thaumaturgetinker:sky_pearl"], "L",
                        {"setting": ["sc:sky_walker", "sc:sky_walker"], "tip": ["reach", "sc:wind_rider"]}),
    "twilight_crystal": ("Twilight Crystal", 0xFF6F5989, ["gem", "advanced"], ["thaumictwilight:twilight_crystal"], "M",
                         {"setting": ["sc:starlit", "lucky"], "tip": ["sc:lich_bane", "lustrous"]}),
    "crepusculum_shard": ("Crepusculum Shard", 0xFF64498B, ["gem", "endgame"],
                          ["thaumictwilight:twilight_heart", "thaumictwilight:greater_twilight_heart"], "L",
                          {"coating": ["sc:hydra_bane", "sc:snow_queen_bane", "bastion"],
                           "tip": ["sc:lich_bane", "sc:ghast_bane"]}),
    # Void Inspire
    "dream_crystal": ("Dream Crystal", 0xFFC8A0F0, ["gem", "endgame"], ["voidinspire:dream_crystal"], "L",
                      {"setting": ["sc:lucid", "sc:sky_walker"], "tip": ["lustrous", "sc:void_edge"]}),
    "inspired_void_core": ("Inspired Void Core", 0xFF3A2A5A, ["gem", "endgame"], ["voidinspire:void_core"], "L",
                           {"coating": ["void_ward", "sc:chant_ward", "hard"], "setting": ["sc:shade", "sc:steadfast"]}),
    "crimson_eye": ("Crimson Eye", 0xFF86304E, ["organic", "endgame"], ["voidinspire:crimson_eye"], "L",
                    {"setting": ["sc:farsight", "mighty"], "tip": ["sc:crimson_rite", "sc:serrated"]}),
    # Occultism
    "awakened_feather": ("Awakened Feather", 0xFFA78FEA, ["organic", "endgame"], ["occultism:awakened_feather"], "L",
                         {"fletching": []}),
    # Pastel
    "dragon_talon": ("Dragon Talon", 0xFF80535F, ["organic", "endgame"], ["pastel:dragon_talon"], "L",
                     {"tip": ["sc:dragonfire", "sharp", "jagged"]}),
    "mermaids_gem": ("Mermaid's Gem", 0xFFB84F34, ["gem", "advanced"], ["pastel:mermaids_gem"], "M",
                     {"setting": ["sc:mermaids_grace", "sc:tidal"], "tip": ["sc:mermaids_grace", "aquatic", "sc:death_roll"]}),
    "shimmerstone_gem": ("Shimmerstone", 0xFFD36D4A, ["gem", "advanced"], ["pastel:shimmerstone_gem"], "M",
                         {"setting": ["sc:gilded", "lucky"], "tip": ["lustrous", "brilliant"]}),
    "storm_stone": ("Storm Stone", 0xFF285A7A, ["gem", "advanced"], ["pastel:storm_stone"], "M",
                    {"tip": ["sc:stormborn", "sc:crippling"], "setting": ["sc:frenzy", "reach"]}),
    "star_fragment": ("Star Fragment", 0xFF7B286D, ["gem", "endgame"], ["pastel:star_fragment"], "L",
                      {"tip": ["sc:starborn", "lucky"], "setting": ["sc:weightless", "lucky"]}),
    "resonance_shard": ("Resonance Shard", 0xFF405FA1, ["gem", "endgame"], ["pastel:resonance_shard"], "L",
                        {"tip": ["sc:overcharge", "sharp"], "setting": ["sc:echo_sense", "sc:farsight"]}),
    # Applied Energistics 2
    "quartz_fiber": ("Quartz Fiber", 0xFFD8E8F0, ["fiber", "intermediate"], ["ae2:quartz_fiber"], "M",
                     {"binding": ["flexible", "lustrous"], "cord": []}),
    "fluix_pearl": ("Fluix Pearl", 0xFF3C3162, ["gem", "advanced"], ["ae2:fluix_pearl"], "L",
                    {"setting": ["reach", "sc:grasp"], "tip": ["sc:me_link", "lustrous"]}),
    # Draconic Evolution
    "dragon_heart": ("Dragon Heart", 0xFFF28226, ["organic", "endgame"], ["draconicevolution:dragon_heart"], "X",
                     {"coating": ["sc:chaos_splinter", "mighty", "sc:second_wind"], "setting": ["mighty", "sc:ambrosial"]}),
    # Excessive Utilities
    "moon_stone": ("Moon Stone", 0xFF9E92AF, ["gem", "advanced"], ["excessive_utilities:moon_stone"], "M",
                   {"setting": ["sc:lunar", "sc:sky_walker"], "tip": ["sc:lunar_fury"]}),
    "sun_crystal": ("Sun Crystal", 0xFFE8D040, ["gem", "advanced"], ["excessive_utilities:sun_crystal"], "M",
                    {"setting": ["sc:solar_flare", "sc:starlight_lens"], "tip": ["sc:solar_flare", "fiery"]}),
    # Powah
    "aerial_pearl": ("Aerial Pearl", 0xFF8A9A88, ["gem", "advanced"], ["powah:aerial_pearl"], "M",
                     {"setting": ["sc:sky_walker", "sc:aer_cap"]}),
    # Ice and Fire
    "dragon_horn": ("Dragon Horn", 0xFF6C6563, ["organic", "endgame"],
                    ["iceandfire:dragon_horn", "iceandfire:dragon_horn_fire", "iceandfire:dragon_horn_ice"], "L",
                    {"tip": ["sharp", "jagged", "sc:armor_breaker"]}),
    "fire_dragon_heart": ("Fire Dragon Heart", 0xFFA84741, ["organic", "endgame"], ["iceandfire:fire_dragon_heart"], "X",
                          {"coating": ["sc:dragons_vigor", "sc:fiery_forge", "fiery", "mighty"], "setting": ["sc:dragons_vigor", "sc:fiery_forge"]}),
    "ice_dragon_heart": ("Ice Dragon Heart", 0xFF365676, ["organic", "endgame"], ["iceandfire:ice_dragon_heart"], "X",
                         {"coating": ["sc:dragons_vigor", "sc:frostproof", "chilled", "mighty"], "setting": ["sc:dragons_vigor", "sc:steadfast"]}),
    "lightning_dragon_heart": ("Lightning Dragon Heart", 0xFF8D528B, ["organic", "endgame"],
                               ["iceandfire:lightning_dragon_heart"], "X",
                               {"coating": ["sc:dragons_vigor", "sc:stormcaller", "sc:insulated", "mighty"],
                                "setting": ["sc:dragons_vigor", "sc:frenzy"]}),
    "hydra_heart": ("Hydra Heart", 0xFF435C48, ["organic", "endgame"], ["iceandfire:hydra_heart"], "L",
                    {"setting": ["sc:dragons_vigor", "sc:disjunction"], "coating": ["sc:dragons_vigor", "sc:disjunction", "bastion"]}),
    "troll_tusk": ("Troll Tusk", 0xFF7E7267, ["organic", "advanced"], ["iceandfire:troll_tusk"], "M",
                   {"tip": ["sc:heavy_blow", "sharp"]}),
    "hippogryph_talon": ("Hippogryph Talon", 0xFF443C41, ["organic", "advanced"], ["iceandfire:hippogryph_talon"], "M",
                         {"tip": ["sharp", "jagged", "sc:ambush"]}),
    "cyclops_eye": ("Cyclops Eye", 0xFF803D41, ["organic", "endgame"], ["iceandfire:cyclops_eye"], "L",
                    {"setting": ["sc:farsight", "sc:lucid"], "tip": ["sc:dread", "sharp"]}),
    "pixie_wings": ("Pixie Wings", 0xFFA268B0, ["organic", "advanced"], ["iceandfire:pixie_wings"], "M",
                    {"fletching": []}),
    # Alex's Mobs
    "bison_fur_strand": ("Bison Fur Strand", 0xFF5A4030, ["organic", "intermediate"], ["alexsmobs:bison_fur"], "M",
                  {"binding": ["flexible", "sc:stampede"], "cord": ["flexible"], "grip": ["flexible", "sc:stampede"], "lining": ["sc:frostproof", "flexible"]}),
    "spiked_turtle_shell": ("Spiked Turtle Shell", 0xFF5C4535, ["organic", "advanced"],
                            ["alexsmobs:spiked_turtle_shell"], "M",
                            {"coating": ["sc:spiked", "sc:shell_up", "bastion"]}),
    "whole_tarantula_hawk_wing": ("Whole Tarantula Hawk Wing", 0xFFB14A30, ["organic", "endgame"],
                            ["alexsmobs:tarantula_hawk_wing"], "L", {"fletching": []}),
    "void_worm_eye": ("Void Worm Eye", 0xFF535094, ["organic", "endgame"], ["alexsmobs:void_worm_eye"], "L",
                      {"setting": ["sc:farsight", "sc:shade"], "tip": ["sc:void_ripper", "sc:void_edge"]}),
    "soul_heart": ("Soul Heart", 0xFF50D8EE, ["organic", "advanced"], ["alexsmobs:soul_heart"], "M",
                   {"setting": ["sc:bloodletting", "sc:ward_shell"], "tip": ["sc:bloodletting", "sc:soul_leech"]}),
    # Antarchy
    "blood_crystal_shard": ("Blood Crystal Shard", 0xFFCC3231, ["gem", "advanced"], ["antarchy:blood_crystal_shard"], "M",
                            {"tip": ["sc:soul_leech", "sharp"], "setting": ["lucky", "sc:ward_shell"]}),
    "tigers_eye": ("Tiger's Eye", 0xFF98461C, ["gem", "advanced"], ["antarchy:tigers_eye"], "M",
                   {"setting": ["lucky", "sc:farsight"], "tip": ["sc:ambush", "sharp"]}),
    "lucid_pearl": ("Lucid Pearl", 0xFF9C2D31, ["gem", "endgame"], ["antarchy:lucid_pearl"], "L",
                    {"setting": ["sc:lucid", "lucky"]}),
    "primordial_scute": ("Primordial Scute", 0xFF5C4C40, ["organic", "endgame"], ["antarchy:primordial_scute"], "L",
                         {"coating": ["sc:scaled", "sc:shell_up", "bastion"]}),
    "typhonite_spike": ("Typhonite Spike", 0xFF233F42, ["gem", "endgame"], ["antarchy:typhonite_spike"], "L",
                        {"tip": ["sharp", "jagged", "sc:serrated"]}),
    "emperor_scorpion_stinger": ("Emperor Scorpion Stinger", 0xFF2D3244, ["organic", "endgame"],
                                 ["antarchy:emperor_scorpion_stinger"], "L",
                                 {"tip": ["sc:emperors_venom", "venom", "sc:grievous_wounds"]}),
    "manticore_wing": ("Manticore Wing", 0xFF5F4E62, ["organic", "endgame"],
                       ["antarchy:manticore_wing", "antarchy:manticore_wings"], "L", {"fletching": []}),
    # Allthemodium
    "piglich_heart": ("Piglich Heart", 0xFFC28B1D, ["organic", "endgame"], ["allthemodium:piglich_heart"], "X",
                      {"coating": ["sc:plunderer", "sc:worldbreaker", "mighty", "bastion"],
                       "setting": ["mighty", "sc:harbingers_bane"]}),
    # Deeper and Darker
    "heart_of_the_deep": ("Heart of the Deep", 0xFF2A4C51, ["organic", "endgame"], ["deeperdarker:heart_of_the_deep"], "L",
                          {"coating": ["sc:wardens_resolve", "sc:sculk_silence", "bastion"],
                           "setting": ["sc:echo_sense", "sc:wardens_resolve"]}),
    # Wyrmroost
    "drake_backplate": ("Drake Backplate", 0xFF375A2A, ["organic", "advanced"], ["wyrmroost:drake_backplate"], "M",
                        {"coating": ["sc:dense", "bastion", "sc:scaled"]}),
    "dragon_soul_crystal": ("Dragon Soul Crystal", 0xFF29577E, ["gem", "endgame"], ["wyrmroost:soul_crystal"], "L",
                            {"setting": ["sc:ward_shell", "mighty"], "tip": ["sc:soul_leech", "sharp"]}),
    # The Undergarden
    "brute_tusk": ("Brute Tusk", 0xFF978A68, ["organic", "advanced"], ["undergarden:brute_tusk"], "M",
                   {"tip": ["sc:utheric", "sharp", "sc:heavy_blow"]}),
    # Mystical Agradditions
    "agradditions_dragon_scale": ("Dragon Scale", 0xFF3A2A4A, ["organic", "endgame"],
                                  ["mysticalagradditions:dragon_scale"], "L",
                                  {"coating": ["sc:chant_ward", "bastion", "sc:dragonhide"]}),
    "withering_soul": ("Withering Soul", 0xFF454848, ["organic", "endgame"], ["mysticalagradditions:withering_soul"], "L",
                       {"tip": ["sc:serrated", "sc:wicked"], "setting": ["sc:harbingers_bane"]}),
    # Hybrid Aquatic
    "black_pearl": ("Black Pearl", 0xFF414147, ["gem", "advanced"], ["hybrid_aquatic:black_pearl"], "M",
                    {"setting": ["sc:shade", "swift_swim"]}),
    "sea_urchin_spine": ("Sea Urchin Spine", 0xFF655160, ["organic", "intermediate"], ["hybrid_aquatic:sea_urchin_spine"],
                         "M", {"tip": ["sharp", "venom"]}),
    # Critters and Companions, Companions
    "dragonfly_wing": ("Dragonfly Wing", 0xFFB6AED9, ["organic", "intermediate"], ["crittersandcompanions:dragonfly_wing"],
                       "M", {"fletching": []}),
    "critter_pearl": ("Pearl", 0xFFA5C1D4, ["gem", "intermediate"], ["crittersandcompanions:pearl"], "M",
                      {"setting": ["sc:tidal", "swift_swim"]}),
    "crystallized_blood": ("Crystallized Blood", 0xFF711F24, ["gem", "advanced"], ["companions:crystallized_blood"], "M",
                           {"tip": ["sc:blood_thirst", "sc:soul_leech"], "setting": ["sc:ward_shell"]}),
    "old_cloth": ("Old Cloth", 0xFF3D4E3F, ["cloth", "basic"], ["companions:old_cloth"], "E",
                  {"grip": ["flexible"], "lining": ["flexible", "sc:chant_ward"], "binding": ["flexible"]}),
    # Quark
    "diamond_heart": ("Heart of Diamond", 0xFF6AC8D0, ["gem", "advanced"], ["quark:diamond_heart"], "M",
                      {"coating": ["hard", "bastion", "sc:onyx_guard"]}),
    "soul_bead": ("Soul Bead", 0xFF289EA1, ["organic", "intermediate"], ["quark:soul_bead"], "M",
                  {"setting": ["sc:lucid", "sc:sculk_silence"]}),
    # Apotheosis
    "godforged_pearl": ("Godforged Pearl", 0xFFE8A040, ["gem", "endgame"], ["apotheosis:godforged_pearl"], "X",
                        {"setting": ["sc:keen_edge", "mighty"], "tip": ["sc:keen_edge", "sc:giant_slayer", "sc:vampiric"]}),
    # ProjectExpansion
    "final_star_shard": ("Final Star Shard", 0xFF8A7AC8, ["gem", "endgame"], ["projectexpansion:final_star_shard"], "X",
                         {"coating": ["mighty", "renew", "sc:emc_condensing"], "setting": ["lucky", "mighty"]}),
}

FLETCH = {"M": (1.1, 1.15), "L": (1.2, 1.2), "X": (1.25, 1.25)}


def parts(tip, coating, setting, binding, cord, grip, lining, fletching):
    """PARTS entries for parts.py, built with its own helpers. Traits come from trait_sets (SETS below)."""
    out = {}
    for mid, (name, color, cats, items, stage, part_traits) in P.items():
        props = {}
        for part in part_traits:
            if part == "tip":
                props["tip"] = tip(*TIP[stage])
            elif part == "coating":
                props["coating"] = coating(*COAT[stage])
            elif part == "setting":
                props["setting"] = setting()
            elif part == "binding":
                props["binding"] = binding(BIND[stage], 0.0)
            elif part == "cord":
                props["cord"] = cord(0.25 if stage in "LX" else 0.2)
            elif part == "grip":
                props["grip"] = grip(0.15, 0.15)
            elif part == "lining":
                props["lining"] = lining(2.0 if stage in "LX" else 0.0)
            elif part == "fletching":
                props["fletching"] = fletching(*FLETCH[stage])
        out[mid] = (name, color, cats, items, props)
    return out


def sets():
    """(material, stage, {part: traits}) for trait_sets.t()."""
    return [(mid, stage, {p: tr for p, tr in pt.items() if tr}) for mid, (_, _, _, _, stage, pt) in P.items()]


# ---------------------------------------------------------------- main materials (metals and gems)
# ProjectExpansion's matters continue ProjectE's ladder above Red Matter, through the Allthemodium tiers,
# with Fading Matter just under Infinity.
MATTERS = [  # id, name, color, harvest tier, (durability, attack, speed, armor, toughness)
    ("magenta_matter", "Magenta Matter", 0xFFC01BAB, "allthemodium", (4700, 10.0, 19.5, 27, 13.5)),
    ("pink_matter", "Pink Matter", 0xFFEA73BC, "allthemodium", (5000, 10.3, 20.0, 27, 14.0)),
    ("purple_matter", "Purple Matter", 0xFF8E1BC0, "vibranium", (5300, 10.7, 20.5, 28, 14.3)),
    ("violet_matter", "Violet Matter", 0xFF601FB8, "vibranium", (5600, 11.0, 21.0, 28, 14.6)),
    ("blue_matter", "Blue Matter", 0xFF1F6CB8, "vibranium", (5900, 11.4, 21.5, 28, 15.0)),
    ("cyan_matter", "Cyan Matter", 0xFF1BBFC8, "unobtainium", (6200, 11.8, 22.0, 29, 15.4)),
    ("green_matter", "Green Matter", 0xFF30E01B, "unobtainium", (6500, 12.1, 22.5, 29, 15.8)),
    ("lime_matter", "Lime Matter", 0xFFC1E01B, "unobtainium", (6800, 12.4, 23.0, 29, 16.2)),
    ("yellow_matter", "Yellow Matter", 0xFFF0DA1B, "allthemodium_alloy", (7200, 12.8, 23.5, 30, 16.5)),
    ("orange_matter", "Orange Matter", 0xFFF0881B, "allthemodium_alloy", (7600, 13.2, 24.0, 30, 17.0)),
    ("white_matter", "White Matter", 0xFFD0D0D0, "allthemodium_alloy", (8000, 13.5, 25.0, 31, 17.0)),
    ("fading_matter", "Fading Matter", 0xFF5D5D5D, "allthemodium_alloy", (8500, 13.8, 25.5, 31, 17.5)),
]

# empowered Actually Additions crystals: one tier above their plain crystal, same signature traits
EMPOWERED = [  # id, name, color, tier, base crystal
    ("empowered_restonia_crystal", "Empowered Restonia Crystal", 0xFFB82020, "diamond", "restonia_crystal"),
    ("empowered_palis_crystal", "Empowered Palis Crystal", 0xFF3E5AAF, "diamond", "palis_crystal"),
    ("empowered_diamatine_crystal", "Empowered Diamatine Crystal", 0xFF55A99E, "netherite", "diamatine_crystal"),
    ("empowered_void_crystal", "Empowered Void Crystal", 0xFF38444B, "diamond", "void_crystal"),
    ("empowered_emeradic_crystal", "Empowered Emeradic Crystal", 0xFF5BC357, "netherite", "emeradic_crystal"),
    ("empowered_enori_crystal", "Empowered Enori Crystal", 0xFF8A8E94, "diamond", "enori_crystal"),
]


def metals(m):
    """MATERIALS entries for add_metals.py, ingredient tags, and TOP ladder rows for the matters."""
    mats, tags, top = {}, {}, {}

    def own(mid, *items):
        tags[f"silentcrossroads:materials/{mid}"] = list(items)
        return f"silentcrossroads:materials/{mid}"

    for mid, name, color, tier, stats in MATTERS:
        dur, atk, spd, armor, tough = stats
        mats[mid] = m(name, "projectexpansion", color, tier, dur, atk, spd, armor, tough, 30, 100,
                      [("silentgear:mighty", 3), ("silentgear:hard", 3)], cats=("metal", "endgame"), casting=False,
                      ingredient=own(mid, f"projectexpansion:{mid}"))
        top[mid] = stats
    for mid, name, color, tier, base in EMPOWERED:
        d = {"diamond": (1500, 4.0, 10.5, 20, 4.5, 22, 60), "netherite": (2400, 6.5, 14.0, 22, 8.5, 22, 75)}[tier]
        mats[mid] = m(name, "actuallyadditions", color, tier, *d, [("silentgear:lustrous", 2)],
                      cats=("gem", "endgame" if tier == "netherite" else "advanced"), casting=False,
                      ingredient=own(mid, f"actuallyadditions:{mid}"))
    mats["dark_power_gem"] = m("Dark Power Gem", "evilcraft", 0xFF643333, "diamond", 1350, 4.0, 9.5, 19, 3.5, 20, 60,
                               [("silentgear:void_ward", 1)], cats=("gem", "advanced"), casting=False,
                               ingredient=own("dark_power_gem", "evilcraft:dark_power_gem"))
    mats["arcanus_dark_matter"] = m("Arcanus Dark Matter", "forbidden_arcanus", 0xFF360048, "netherite", 2600, 7.0,
                                    13.0, 23, 8.5, 24, 85, [("silentgear:void_ward", 2)], cats=("gem", "endgame"),
                                    casting=False, ingredient=own("arcanus_dark_matter", "forbidden_arcanus:dark_matter"))
    mats["ichorium"] = m("Ichorium", "thaumaturge_tinkerer", 0xFFC86030, "netherite", 3400, 8.0, 16.0, 24, 11.0, 26, 90,
                         [("silentgear:renew", 2)], cats=("metal", "endgame"), casting=False,
                         ingredient=own("ichorium", "thaumaturge_tinkerer:ichor_ingot", "thaumaturgictinkerer:ichorium_ingot",
                                             "thaumaturgetinker:ichorium"))
    mats["charged_buddysteel"] = m("Charged Buddysteel", "buddycards", 0xFF767CAA, "diamond", 1000, 3.5, 10.5, 18, 2.0,
                                   24, 60, [("silentgear:lucky", 1)], casting=False,
                                   ingredient=own("charged_buddysteel", "buddycards:charged_buddysteel_ingot"))
    mats["true_perfect_buddysteel"] = m("True Perfect Buddysteel", "buddycards", 0xFFB070A8, "netherite", 2300, 6.5,
                                        14.0, 22, 8.0, 28, 85, [("silentgear:lucky", 3)], cats=("metal", "endgame"),
                                        casting=False, ingredient=own("true_perfect_buddysteel",
                                                                      "buddycards:true_perfect_buddysteel_ingot"))
    return mats, tags, top


MAIN_SETS = [  # (material, stage or None for its tier's stage, {part: traits})
    ("dark_power_gem", None, {"main": ["void_ward", "sc:wicked", "mighty", "cursed"], "setting": ["sc:shade", "sc:lucid"]}),
    ("arcanus_dark_matter", None, {"main": ["void_ward", "sc:void_edge", "hard", "sc:aureal_drain"],
                              "setting": ["sc:shade", "sc:aureal_focus"]}),
    ("ichorium", None, {"main": ["sc:ichor_flow", "mighty", "renew", "lustrous"]}),
    ("charged_buddysteel", None, {"main": ["lucky", "sc:static_charge", "malleable", "brilliant"]}),
    ("true_perfect_buddysteel", None, {"main": ["sc:trophy_hunter", "lucky", "fortunate", "brilliant", "gold_digger",
                                                "sc:lucky_strike", "mighty"]}),
] + [(mid, None, {"main": ["sc:unbreakable", "mighty", "hard", "malleable", "sc:emc_condensing"]
                  + (["renew"] if i >= 6 else []) + ["sc:matter_mastery"]}) for i, (mid, *_rest) in enumerate(MATTERS)]
