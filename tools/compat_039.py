"""0.39: twenty new mods. Tech: Extended Crafting, Evolved Mekanism, MEGA Cells, RFTools Base, Mekanism Elements,
Create Nuclear and Northstar. Magic: Goety, ElementalCraft and Ars Elemental. Adventure: Monster Plus, Mutant Monsters
and The Graveyard. Creatures: Naturalist, Caverns & Chasms, Fossils and Archaeology: Legacy, Friends&Foes,
Environmental and Better Archeology. Ores: Megalo's AIO (eleven of its metals the pack doesn't have yet).

Create Crafts & Additions, Create: Alloyed, Oreganized and Atmospheric need nothing: their metals (electrum, steel,
bronze, silver, lead, tin) are tagged and Silent Gear's own materials already take them, and Atmospheric is wood.
ElementalCraft ships seven Silent Gear materials of its own; these are the ones it doesn't.

Item ids, tags, recipes, loot and colours come from the mods' jars (the "silent foundry test" pack, 2026-12-30). Every
material only loads where its mod is installed: metals and gems go through a c: tag (filled here when the mod
doesn't tag its own item), parts list the mod's item ids.

Merged in by the same tools as compat_038.py: group5.py (metals and gems), compat_035.py (parts and main-material trait
sets), metal_difficulty.py (where each comes from), traits.py, mod_names.py, bonuses.py and difficulty_info.py.
"""

EC, EVM, MEGA, RFT, MEL, CN, NS = ("extendedcrafting", "evolvedmekanism", "megacells", "rftoolsbase",
                                   "mekanismelements", "createnuclear", "northstar")
GOE, ELC, ARE = "goety", "elementalcraft", "ars_elemental"
MP, MUT, GY = "monsterplus", "mutantmonsters", "graveyard"
NAT, CC, FOS, FF, ENV, BA = ("naturalist", "caverns_and_chasms", "fossilslegacy", "friendsandfoes", "environmental",
                             "betterarcheology")
MEG = "megalosaio"

# starting head stats by stage (balance.py lifts any that fall short of their difficulty's stage):
# tier, durability, attack, speed, armor, toughness, enchantability, rarity
STAGE = {
    1.0: ("iron", 450, 2.0, 7.0, 13, 0.0, 16, 30),
    1.5: ("iron", 600, 2.5, 7.5, 15, 0.5, 18, 35),
    2.0: ("iron", 750, 3.0, 8.0, 16, 1.0, 18, 40),
    2.5: ("diamond", 1100, 3.5, 8.5, 18, 1.5, 18, 50),
    3.0: ("diamond", 1400, 4.0, 9.0, 19, 2.0, 18, 55),
    3.5: ("netherite", 1800, 4.5, 9.5, 20, 2.5, 18, 60),
    4.0: ("netherite", 2100, 5.0, 10.0, 21, 3.0, 20, 65),
    4.5: ("netherite", 2500, 5.5, 10.5, 22, 3.5, 20, 75),
    5.0: ("netherite", 3000, 6.0, 11.0, 24, 4.0, 22, 85),
}
# a material's feel moves its starting stats a little: heavy hits harder and swings slower, light the other way
STYLE = {"heavy": (1.1, 1.15, 0.9), "light": (0.9, 0.9, 1.15), "soft": (0.8, 0.9, 1.1), "hard": (1.15, 1.05, 0.95)}


def stats(d, style=None):
    key = min(STAGE, key=lambda k: abs(k - d))
    tier, dur, atk, spd, armor, tough, ench, rarity = STAGE[key]
    fd, fa, fs = STYLE.get(style, (1.0, 1.0, 1.0))
    return tier, int(round(dur * fd, -1)), round(atk * fa * 2) / 2, round(spd * fs * 2) / 2, armor, tough, ench, rarity


# id: (name, mod, colour, stage difficulty, style, [Silent Gear traits], molten temperature, forms)
# forms: ingot/nugget/block/raw item ids to add to our c: tags when the mod doesn't tag them, and the tag name
METALS = {
    # Extended Crafting: iron with black dye, redstone or ender pearls; the flux and ender crafters' upgrades; the
    # elite table's crystaltine (nether stars); the ultimate table's ingot of every ingot
    "black_iron": ("Black Iron", EC, 0xFF5B5B5B, 1.0, "heavy", ["heavy", "sturdy"], 1100, {"nugget": f"{EC}:black_iron_nugget", "block": f"{EC}:black_iron_block"}),
    "redstone_ingot": ("Redstone Ingot", EC, 0xFF850600, 1.0, "soft", ["soft", "malleable"], 1000, {"nugget": f"{EC}:redstone_nugget", "block": f"{EC}:redstone_ingot_block"}),
    "ender_ingot": ("Ender Ingot", EC, 0xFF105F52, 2.0, "light", ["light", "malleable"], 1100, {"nugget": f"{EC}:ender_nugget", "block": f"{EC}:ender_ingot_block"}),
    "enhanced_redstone_ingot": ("Enhanced Redstone Ingot", EC, 0xFF853300, 2.5, None, ["malleable", "accelerate"],
                                1200, {"nugget": f"{EC}:enhanced_redstone_nugget", "block": f"{EC}:enhanced_redstone_ingot_block"}),
    "enhanced_ender_ingot": ("Enhanced Ender Ingot", EC, 0xFF0A5965, 4.0, "light", ["light", "stellar"], 1400, {"nugget": f"{EC}:enhanced_ender_nugget", "block": f"{EC}:enhanced_ender_ingot_block"}),
    "crystaltine": ("Crystaltine", EC, 0xFF7EC6E4, 4.0, None, ["lustrous", "refractive"], 1500, {"nugget": f"{EC}:crystaltine_nugget", "block": f"{EC}:crystaltine_block"}),
    "the_ultimate": ("The Ultimate Ingot", EC, 0xFFD3D3D3, 5.0, "hard", ["mighty", "sturdy"], 1900,
                     {"tag": "the_ultimate", "nugget": f"{EC}:the_ultimate_nugget", "block": f"{EC}:the_ultimate_block"}),
    # Evolved Mekanism: redstone compressed with osmium, gold through spent nuclear waste, netherite chemixed with
    # lithium and plastic; its noctis rozuli ore
    "refined_redstone": ("Refined Redstone", EVM, 0xFF8C181B, 2.0, "soft", ["malleable", "soft"], 1100, {"nugget": f"{EVM}:nugget_refined_redstone", "block": f"{EVM}:block_refined_redstone"}),
    "better_gold": ("Better Gold", EVM, 0xFFEBCF54, 3.0, "soft", ["soft", "lustrous"], 1200, {"nugget": f"{EVM}:nugget_better_gold", "block": f"{EVM}:block_better_gold"}),
    "plaslitherite": ("Plaslitherite", EVM, 0xFF727372, 3.5, "light", ["light", "sturdy"], 1500, {"nugget": f"{EVM}:nugget_plaslitherite", "block": f"{EVM}:block_plaslitherite"}),
    # MEGA Cells: AE2 sky stone, charged certus and an ingot, thrown in lava
    "sky_steel": ("Sky Steel", MEGA, 0xFF3A3F3C, 2.0, "hard", ["hard", "sturdy"], 1300, {"block": f"{MEGA}:sky_steel_block"}),
    "sky_bronze": ("Sky Bronze", MEGA, 0xFF875B38, 2.0, None, ["malleable", "sturdy"], 1200, {"block": f"{MEGA}:sky_bronze_block"}),
    "sky_osmium": ("Sky Osmium", MEGA, 0xFF755F87, 2.5, "heavy", ["hard", "heavy"], 1400, {"block": f"{MEGA}:sky_osmium_block"}),
    # Mekanism Elements: beryllium (its dust smelted) and refined californium (late chemistry)
    "beryllium": ("Beryllium", MEL, 0xFF56F06A, 2.5, "light", ["light", "sturdy"], 1300, {}),
    "refined_californium": ("Refined Californium", MEL, 0xFFDE953F, 4.5, "heavy", ["mighty", "heavy"], 1700,
                            {"ingot": f"{MEL}:ingot_refined_californium"}),
    # Create Nuclear: thorium ore
    "thorium": ("Thorium", CN, 0xFF29A8B3, 1.5, "heavy", ["heavy", "malleable"], 1300, {"nugget": f"{CN}:thorium_nugget", "block": f"{CN}:thorium_block", "raw": f"{CN}:raw_thorium"}),
    # Northstar: titanium, raw martian iron and volcanic ash compacted hot (Mars)
    "martian_steel": ("Martian Steel", NS, 0xFF626B65, 3.5, "hard", ["sturdy", "hard"], 1500, {"block": f"{NS}:martian_steel_block"}),
    # Goety: iron in the cursed infuser; pale steel from it with iron, lapis and coal; dark alloy in the necro brazier
    # with soul energy
    "cursed_metal": ("Cursed Metal", GOE, 0xFF28475C, 1.5, None, ["cursed", "malleable"], 1100,
                     {"ingot": f"{GOE}:cursed_ingot", "block": f"{GOE}:cursed_metal_block"}),
    "pale_steel": ("Pale Steel", GOE, 0xFF7A9392, 2.0, "hard", ["sturdy", "malleable"], 1300,
                   {"ingot": f"{GOE}:pale_steel_ingot", "block": f"{GOE}:pale_steel_block"}),
    "dark_alloy": ("Dark Alloy", GOE, 0xFF25252F, 2.5, "hard", ["hard", "cursed"], 1400,
                   {"ingot": f"{GOE}:dark_ingot", "block": f"{GOE}:dark_metal_block"}),
    # The Graveyard: iron with corruption (its corrupted illagers and crypts)
    "dark_iron": ("Dark Iron", GY, 0xFF404040, 2.0, "hard", ["hard", "cursed"], 1200,
                  {"ingot": f"{GY}:dark_iron_ingot", "block": f"{GY}:dark_iron_block"}),
    # Caverns & Chasms: netherite scrap and silver
    "necromium": ("Necromium", CC, 0xFF556C64, 2.5, "hard", ["hard", "fireproof"], 1500, {"nugget": f"{CC}:necromium_nugget", "block": f"{CC}:necromium_block"}),
}
# Megalo's AIO: none of its items carry c: tags, so these add them (ingot, nugget, block and raw)
for _m, _n, _c, _d, _s, _t in (
        ("cobalt", "Cobalt", 0xFF2D7C9A, 1.5, "light", ["hard", "malleable"]),
        ("chromium", "Chromium", 0xFF727C84, 1.5, "hard", ["sturdy", "lustrous"]),
        ("manganese", "Manganese", 0xFFC0645A, 1.5, "hard", ["hard", "brittle"]),
        ("molybdenum", "Molybdenum", 0xFF5A97B9, 1.5, None, ["heat_resistant", "sturdy"]),
        ("magnesium", "Magnesium", 0xFF655C6A, 1.5, "light", ["light", "flammable"]),
        ("niobium", "Niobium", 0xFFC83838, 2.0, "light", ["light", "malleable"]),
        ("hafnium", "Hafnium", 0xFFB4796F, 2.0, "heavy", ["heat_resistant", "heavy"]),
        ("rhodium", "Rhodium", 0xFFCB8136, 2.0, "soft", ["lustrous", "refractive"]),
        ("vanadium", "Vanadium", 0xFFAC9EA4, 3.0, "hard", ["sturdy", "hard"]),
        ("tantalum", "Tantalum", 0xFFE9A474, 3.0, "heavy", ["heavy", "heat_resistant"]),
        ("scandium", "Scandium", 0xFF7FD67C, 3.0, "light", ["light", "sturdy"])):
    METALS[_m] = (_n, MEG, _c, _d, _s, _t, 1400, {"ingot": f"{MEG}:{_m}_ingot", "nugget": f"{MEG}:{_m}_nugget",
                                                  "block": f"{MEG}:{_m}_block", "raw": f"{MEG}:raw_{_m}"})

# each metal's ingot (the mods below tag their own, so this is only where casting puts the molten metal)
INGOT = {
    "black_iron": f"{EC}:black_iron_ingot", "redstone_ingot": f"{EC}:redstone_ingot", "ender_ingot": f"{EC}:ender_ingot",
    "enhanced_redstone_ingot": f"{EC}:enhanced_redstone_ingot", "enhanced_ender_ingot": f"{EC}:enhanced_ender_ingot",
    "crystaltine": f"{EC}:crystaltine_ingot", "the_ultimate": f"{EC}:the_ultimate_ingot",
    "refined_redstone": f"{EVM}:ingot_refined_redstone", "better_gold": f"{EVM}:ingot_better_gold",
    "plaslitherite": f"{EVM}:ingot_plaslitherite", "sky_steel": f"{MEGA}:sky_steel_ingot",
    "sky_bronze": f"{MEGA}:sky_bronze_ingot", "sky_osmium": f"{MEGA}:sky_osmium_ingot",
    "beryllium": f"{MEL}:ingot_beryllium", "thorium": f"{CN}:thorium_ingot", "martian_steel": f"{NS}:martian_steel_ingot",
    "necromium": f"{CC}:necromium_ingot",
}
# the mods' own tags for the forms they do tag
OWN_TAG = {"redstone_ingot": "redstone_ingot", "ender_ingot": "ender_ingot",
           "enhanced_redstone_ingot": "enhanced_redstone_ingot", "enhanced_ender_ingot": "enhanced_ender_ingot"}

# id: (name, mod, colour, stage difficulty, style, [Silent Gear traits], items or None (the mod tags it), tag)
GEMS = {
    "noctis_rozuli": ("Noctis Rozuli", EVM, 0xFFD85C9C, 2.0, None, ["refractive", "lustrous"], None, None),
    "dimensional_shard": ("Dimensional Shard", RFT, 0xFF89CDCB, 2.0, "light", ["refractive", "light"],
                          [f"{RFT}:dimensionalshard"], None),
    "infused_diamond": ("Infused Diamond", RFT, 0xFF83D4CA, 2.5, None, ["lustrous", "refractive"],
                        [f"{RFT}:infused_diamond"], None),
    "lunar_sapphire": ("Polished Lunar Sapphire", NS, 0xFF5855A8, 3.5, None, ["lustrous", "refractive"],
                       [f"{NS}:polished_lunar_sapphire"], None),
    "jade": ("Jade", GOE, 0xFF52745F, 1.5, None, ["lustrous", "renew"], [f"{FOS}:jade"], None),
    "awakened_emerald": ("Awakened Emerald", GOE, 0xFF5ACB9E, 1.5, None, ["lustrous", "lucky"],
                         [f"{GOE}:magic_emerald"], None),
    "pristine_fire_gem": ("Pristine Fire Gem", ELC, 0xFFC5624F, 3.0, None, ["fiery", "refractive"],
                          [f"{ELC}:pristine_fire_gem"], None),
    "pristine_water_gem": ("Pristine Water Gem", ELC, 0xFF6859CE, 3.0, None, ["aquatic", "refractive"],
                           [f"{ELC}:pristine_water_gem"], None),
    "pristine_earth_gem": ("Pristine Earth Gem", ELC, 0xFF25862D, 3.0, "hard", ["sturdy", "refractive"],
                           [f"{ELC}:pristine_earth_gem"], None),
    "pristine_air_gem": ("Pristine Air Gem", ELC, 0xFFCACA5A, 3.0, "light", ["light", "refractive"],
                         [f"{ELC}:pristine_air_gem"], None),
    "ancient_crystal": ("Ancient Crystal", MP, 0xFF8A2066, 2.0, None, ["refractive", "brittle"],
                        [f"{MP}:ancient_crystal"], None),
    "abyssal_dark_gem": ("Abyssal Dark Gem", MP, 0xFF433B4A, 2.5, None, ["cursed", "refractive"],
                         [f"{MP}:dark_gem"], None),
    "spinel": ("Spinel", CC, 0xFFB05F96, 1.5, None, ["refractive", "lustrous"], None, None),
    "zirconia": ("Zirconia", CC, 0xFFAD99A4, 2.5, None, ["refractive", "brittle"], None, None),
    "turquoise": ("Turquoise", CC, 0xFF7D9F9A, 2.5, None, ["lustrous", "renew"], None, None),
    "scarab_gem": ("Scarab Gem", FOS, 0xFFA0521B, 1.5, "hard", ["lustrous", "hard"], [f"{FOS}:scarab_gem"], None),
}


# ---------------------------------------------------------------------------------------------- metals and gems
def mains(metal, gem, T, GEM_TAGS):
    """Called from group5.add with its metal()/gem() helpers (same arguments)."""
    for mid, (name, mod, color, d, style, traits, temp, forms) in METALS.items():
        tag = forms.get("tag") or OWN_TAG.get(mid, mid)
        kw = {k: v for k, v in forms.items() if k in ("ingot", "nugget", "block", "raw")}
        kw.setdefault("ingot", INGOT.get(mid))  # the casting result, and harmless in a tag that already has it
        metal(mid, name, mod, color, *stats(d, style), T(*[(f"silentgear:{t}", 1) for t in traits]), temp,
              tag=tag, **kw)
    for mid, (name, mod, color, d, style, traits, items, tag) in GEMS.items():
        gem(mid, name, mod, color, *stats(d, style), T(*[(f"silentgear:{t}", 1) for t in traits]), items or [],
            tag=tag)


# main materials and their trait lists ("sc:" are Silent Crossroads traits)
MAIN_SETS = [
    # Extended Crafting
    ("black_iron", {"main": ["heavy", "sturdy", "sc:dense"]}),
    ("redstone_ingot", {"main": ["soft", "malleable", "sc:conductive"]}),
    ("ender_ingot", {"main": ["light", "malleable", "sc:ender_pocket"]}),
    ("enhanced_redstone_ingot", {"main": ["malleable", "accelerate", "sc:flux_capacitor"]}),
    ("enhanced_ender_ingot", {"main": ["light", "stellar", "sc:ender_pocket", "sc:endest_warp"]}),
    ("crystaltine", {"main": ["lustrous", "refractive", "sc:prismatic", "sc:starlit"]}),
    ("the_ultimate", {"main": ["mighty", "sturdy", "sc:eternal", "sc:overdrive"]}),
    # Evolved Mekanism
    ("refined_redstone", {"main": ["malleable", "soft", "sc:conductive", "sc:pulse"]}),
    ("better_gold", {"main": ["soft", "lustrous", "sc:radiation_shield", "sc:gilded"]}),
    ("plaslitherite", {"main": ["light", "sturdy", "sc:radiation_shield", "sc:power_core"]}),
    ("noctis_rozuli", {"main": ["refractive", "lustrous", "sc:lunar"], "setting": ["sc:lunar", "lucky"]}),
    # MEGA Cells
    ("sky_steel", {"main": ["hard", "sturdy", "sc:me_link"]}),
    ("sky_bronze", {"main": ["malleable", "sturdy", "sc:me_link", "sc:certus_spark"]}),
    ("sky_osmium", {"main": ["hard", "heavy", "sc:me_link", "sc:dense"]}),
    # RFTools Base
    ("dimensional_shard", {"main": ["refractive", "light", "sc:farsight"], "setting": ["sc:farsight", "lucky"]}),
    ("infused_diamond", {"main": ["lustrous", "refractive", "sc:energy_core"], "setting": ["lucky", "mighty"]}),
    # Mekanism Elements, Create Nuclear
    ("beryllium", {"main": ["light", "sturdy", "sc:radiation_shield"]}),
    ("refined_californium", {"main": ["mighty", "heavy", "sc:fission_core", "sc:radiation_shield"]}),
    ("thorium", {"main": ["heavy", "malleable", "sc:fission_core"]}),
    # Northstar
    ("martian_steel", {"main": ["sturdy", "hard", "sc:zero_g", "sc:sand_runner"]}),
    ("lunar_sapphire", {"main": ["lustrous", "refractive", "sc:moon_mend"], "setting": ["sc:lunar", "lucky"]}),
    # Goety
    ("cursed_metal", {"main": ["cursed", "malleable", "sc:soul_siphon"]}),
    ("pale_steel", {"main": ["sturdy", "malleable", "sc:undead_bane"]}),
    ("dark_alloy", {"main": ["hard", "cursed", "sc:soul_leech", "sc:grim_harvest"]}),
    ("jade", {"main": ["lustrous", "renew", "sc:verdant"], "setting": ["lucky", "renew"]}),
    ("awakened_emerald", {"main": ["lustrous", "lucky", "sc:soul_harvest"], "setting": ["lucky", "mighty"]}),
    # ElementalCraft
    ("pristine_fire_gem", {"main": ["fiery", "refractive", "sc:kindling"], "setting": ["fiery", "mighty"]}),
    ("pristine_water_gem", {"main": ["aquatic", "refractive", "sc:tidal"], "setting": ["aquatic", "lucky"]}),
    ("pristine_earth_gem", {"main": ["sturdy", "refractive", "sc:rooted"], "setting": ["lucky", "mighty"]}),
    ("pristine_air_gem", {"main": ["light", "refractive", "sc:swiftness"], "setting": ["lucky", "lustrous"]}),
    # Monster Plus, The Graveyard
    ("ancient_crystal", {"main": ["refractive", "brittle", "sc:luminous"], "setting": ["sc:luminous", "lucky"]}),
    ("abyssal_dark_gem", {"main": ["cursed", "refractive", "sc:dread", "sc:soul_leech"],
                          "setting": ["mighty", "cursed"]}),
    ("dark_iron", {"main": ["hard", "cursed", "sc:undead_bane"]}),
    # Caverns & Chasms, Fossils and Archaeology
    ("spinel", {"main": ["refractive", "lustrous", "sc:lucky_strike"], "setting": ["lucky", "mighty"]}),
    ("zirconia", {"main": ["refractive", "brittle", "sc:prismatic"], "setting": ["lucky", "lustrous"]}),
    ("turquoise", {"main": ["lustrous", "renew", "sc:second_wind"], "setting": ["lucky", "renew"]}),
    ("necromium", {"main": ["hard", "fireproof", "sc:soul_leech", "sc:undead_bane"]}),
    ("scarab_gem", {"main": ["lustrous", "hard", "sc:sand_runner"], "setting": ["lucky", "mighty"]}),
    # Megalo's AIO
    ("cobalt", {"main": ["hard", "malleable", "sc:frenzy"]}),
    ("chromium", {"main": ["sturdy", "lustrous", "sc:polished"]}),
    ("manganese", {"main": ["hard", "brittle", "sc:heavy_blow"]}),
    ("molybdenum", {"main": ["heat_resistant", "sturdy", "sc:searing"]}),
    ("magnesium", {"main": ["light", "flammable", "sc:kindling"]}),
    ("niobium", {"main": ["light", "malleable", "sc:conductive"]}),
    ("hafnium", {"main": ["heat_resistant", "heavy", "sc:radiation_shield"]}),
    ("rhodium", {"main": ["lustrous", "refractive", "sc:gilded"]}),
    ("vanadium", {"main": ["sturdy", "hard", "sc:ironclad"]}),
    ("tantalum", {"main": ["heavy", "heat_resistant", "sc:bulwark"]}),
    ("scandium", {"main": ["light", "sturdy", "sc:swiftness"]}),
]


# ---------------------------------------------------------------------------------------------- parts
# id: (name, color, categories, items, stage, {part: [traits]}), like compat_036.P
P = {
    # ---- Northstar: space-suit fabric (string and wool) and dried bamboo fibre
    "durable_fabric": ("Durable Fabric", 0xFF758689, ["cloth", "basic"], [f"{NS}:durable_fabric"], "E",
                       {"binding": ["flexible"], "lining": ["sc:frostproof", "flexible"], "grip": ["flexible"]}),
    "dry_plant_fiber": ("Dry Plant Fiber", 0xFF5E6B44, ["fiber", "basic"], [f"{NS}:dry_plant_fiber"], "E",
                        {"cord": [], "binding": ["flexible", "organic"]}),
    # ---- Goety: crypt ectoplasm, black wolves' teeth and the Brood Mother's fang
    "ectoplasm": ("Ectoplasm", 0xFF4EAAD2, ["organic", "intermediate"], [f"{GOE}:ectoplasm"], "M",
                  {"binding": ["light", "flexible"], "coating": ["sc:soulbound", "light"]}),
    "savage_tooth": ("Savage Tooth", 0xFFC1BD9F, ["organic", "intermediate"], [f"{GOE}:savage_tooth"], "M",
                     {"tip": ["jagged", "sc:serrated"]}),
    "venomous_fang": ("Venomous Fang", 0xFF2F5A50, ["organic", "advanced"], [f"{GOE}:venomous_fang"], "L",
                      {"tip": ["venom", "sc:paralytic_venom"]}),
    # ---- ElementalCraft: the pure crystal (the four elemental crystals pure-infused into a diamond)
    "pure_crystal": ("Pure Crystal", 0xFFC8C8D2, ["gem", "intermediate"], [f"{ELC}:purecrystal"], "M",
                     {"setting": ["lucky", "lustrous"]}),
    # ---- Ars Elemental
    "anima_essence": ("Anima Essence", 0xFF969595, ["organic", "intermediate"], [f"{ARE}:anima_essence"], "M",
                      {"binding": ["renew", "flexible"]}),
    # ---- Monster Plus
    "ethereal_essence": ("Ethereal Essence", 0xFF626779, ["organic", "intermediate"], [f"{MP}:spectral_essence"], "M",
                         {"binding": ["light", "flexible"], "fletching": ["sc:keen_flight"]}),
    "soulflame_powder": ("Soulflame Powder", 0xFF1DB3B8, ["organic", "intermediate"], [f"{MP}:soulflame_powder"], "M",
                         {"coating": ["fiery", "sc:kindling"]}),
    # ---- Mutant Monsters
    "creeper_shard": ("Creeper Shard", 0xFF30851E, ["gem", "advanced"], [f"{MUT}:creeper_shard"], "M",
                      {"tip": ["crushing", "sc:cannon_blast"]}),
    "mutant_skeleton_bone": ("Mutant Skeleton Bone", 0xFFA2938D, ["organic", "advanced"],
                             [f"{MUT}:mutant_skeleton_rib", f"{MUT}:mutant_skeleton_limb"], "M",
                             {"rod": ["sturdy", "sc:heavy_blow"]}),
    # ---- Naturalist
    "fur": ("Fur", 0xFF5C3B1E, ["organic", "basic"], [f"{NAT}:fur"], "E",
            {"lining": ["sc:frostproof", "flexible"], "grip": ["flexible"]}),
    "hide": ("Hide", 0xFF956D47, ["organic", "basic"], [f"{NAT}:hide"], "E",
             {"binding": ["flexible"], "grip": ["flexible", "sturdy"], "lining": ["flexible", "sturdy"]}),
    "animal_tooth": ("Tooth", 0xFFB6B081, ["organic", "intermediate"], [f"{NAT}:tooth"], "M",
                     {"tip": ["sharp", "sc:serrated"]}),
    "zobster_claw": ("Zobster Claw", 0xFF417060, ["organic", "intermediate"], [f"{NAT}:zobster_claw"], "M",
                     {"tip": ["crushing", "aquatic"]}),
    # ---- Fossils and Archaeology: Legacy
    "relic_scrap": ("Relic Scrap", 0xFF8C7144, ["metal", "basic"], [f"{FOS}:relic_scrap"], "E",
                    {"binding": ["malleable"], "coating": ["sturdy"]}),
    "tyrannosaurus_tooth": ("Tyrannosaurus Tooth", 0xFFB08050, ["organic", "advanced"],
                            [f"{FOS}:tyrannosaurus_tooth"], "L", {"tip": ["jagged", "sc:grievous_wounds"]}),
    "therizinosaurus_claws": ("Therizinosaurus Claws", 0xFF868686, ["organic", "advanced"],
                              [f"{FOS}:therizinosaurus_claws"], "L", {"tip": ["sharp", "sc:frenzy"]}),
    # ---- Friends&Foes
    "penguin_feather": ("Penguin Feather", 0xFF927638, ["organic", "basic"], [f"{FF}:penguin_feather"], "E",
                        {"fletching": ["sc:keen_flight"]}),
    "barnacle_tooth": ("Barnacle Tooth", 0xFF4E877B, ["organic", "intermediate"], [f"{FF}:barnacle_tooth"], "M",
                       {"tip": ["jagged", "sc:death_roll"]}),
    "wildfire_crown_fragment": ("Wildfire Crown Fragment", 0xFF7A2A18, ["metal", "advanced"],
                                [f"{FF}:wildfire_crown_fragment"], "L",
                                {"coating": ["fireproof", "sc:magma_bite"], "setting": ["fiery", "mighty"]}),
    # ---- Environmental
    "yak_hair": ("Yak Hair", 0xFF956234, ["fiber", "basic"], [f"{ENV}:yak_hair"], "E",
                 {"cord": [], "binding": ["flexible"], "lining": ["sc:frostproof", "flexible"]}),
    # ---- Better Archeology
    "artifact_shards": ("Artifact Shards", 0xFF8A5A4E, ["gem", "intermediate"], [f"{BA}:artifact_shards"], "M",
                        {"setting": ["lucky", "lustrous"]}),
}
# items that join an existing material (Spawn's snail shells; Friends&Foes' crab claw is added in parts.py)
EXTRA_ITEMS = {"snail_shell": [f"{NAT}:snail_shell"]}


# ---------------------------------------------------------------------------------------------- difficulty
# id: (source, details, depth, gate, note), as in metal_difficulty.METALS
DIFF_METALS = {
    "black_iron": ("crafted", 1.0, 1, 0.0, "iron ingots and black dye (Extended Crafting)"),
    "redstone_ingot": ("crafted", 1.0, 1, 0.0, "iron ingots and redstone (Extended Crafting)"),
    "ender_ingot": ("crafted", 1.75, 1, 0.0, "iron ingots and ender pearls"),
    "enhanced_redstone_ingot": ("crafted", 2.0, 2, 0.0, "redstone ingots and a flux star in the flux crafter"),
    "enhanced_ender_ingot": ("crafted", 3.75, 2, 0.0, "ender ingots and an ender star (a nether star) in the ender "
                                                      "crafter"),
    "crystaltine": ("crafted", 3.75, 1, 0.0, "the elite crafting table: diamonds, lapis, iron, gold and two nether "
                                             "stars"),
    "the_ultimate": ("crafted", 4.5, 2, 0.0, "the ultimate crafting table: an ingot of every kind and nether stars"),
    "refined_redstone": ("machine", 1.5, 1, 0.25, "redstone compressed with osmium (Mekanism's osmium compressor)"),
    "better_gold": ("machine", 3.0, 1, 0.0, "gold through spent nuclear waste (a fission reactor's)"),
    "plaslitherite": ("machine", 3.0, 2, 0.0, "netherite chemixed with lithium and HDPE pellets"),
    "sky_steel": ("crafted", 2.0, 1, 0.0, "iron, charged certus and sky stone dropped in lava (AE2 meteorites)"),
    "sky_bronze": ("crafted", 2.0, 1, 0.0, "copper, charged certus and sky stone dropped in lava"),
    "sky_osmium": ("crafted", 2.0, 1, 0.0, "osmium, charged certus and sky stone dropped in lava"),
    "beryllium": ("machine", 2.25, 2, 0.0, "beryllium dust from Mekanism Elements' chemistry, smelted"),
    "refined_californium": ("machine", 4.0, 2, 0.0, "californium refined at the end of Mekanism Elements' chain"),
    "thorium": ("ore", ("overworld", "uncommon"), 1, 0.0, "Overworld ore (Create Nuclear)"),
    "martian_steel": ("crafted", 3.25, 2, 0.0, "titanium, raw martian iron and volcanic ash compacted hot (Mars, a "
                                               "rocket away); also in Mars base chests"),
    "cursed_metal": ("crafted", 1.25, 1, 0.25, "iron in Goety's cursed infuser"),
    "pale_steel": ("crafted", 1.5, 1, 0.0, "cursed metal with iron, lapis and coal"),
    "dark_alloy": ("crafted", 2.0, 2, 0.0, "cursed metal, sculk and a ghast tear or essence of shadow in the necro "
                                           "brazier (soul energy)"),
    "dark_iron": ("crafted", 2.0, 1, 0.0, "iron and corruption, from the Graveyard's corrupted illagers and crypts"),
    "necromium": ("crafted", 2.5, 1, 0.0, "four netherite scrap and four silver"),
    "cobalt": ("ore", ("overworld", "uncommon"), 1, 0.0, "Overworld ore (Megalo's AIO)"),
    "chromium": ("ore", ("overworld", "uncommon"), 1, 0.0, "Overworld ore (Megalo's AIO)"),
    "manganese": ("ore", ("overworld", "uncommon"), 1, 0.0, "Overworld ore (Megalo's AIO)"),
    "molybdenum": ("ore", ("overworld", "uncommon"), 1, 0.0, "Overworld ore (Megalo's AIO)"),
    "magnesium": ("ore", ("overworld", "uncommon"), 1, 0.0, "Overworld ore (Megalo's AIO)"),
    "niobium": ("ore", ("nether", "uncommon"), 1, 0.0, "Nether ore (Megalo's AIO)"),
    "hafnium": ("ore", ("nether", "uncommon"), 1, 0.0, "Nether ore (Megalo's AIO)"),
    "rhodium": ("ore", ("nether", "uncommon"), 1, 0.0, "Nether ore (Megalo's AIO)"),
    "vanadium": ("ore", ("end", "uncommon"), 1, 0.0, "End ore (Megalo's AIO)"),
    "tantalum": ("ore", ("end", "uncommon"), 1, 0.0, "End ore (Megalo's AIO)"),
    "scandium": ("ore", ("end", "uncommon"), 1, 0.0, "End ore (Megalo's AIO)"),
}
DIFF_GEMS = {
    "noctis_rozuli": ("ore", ("overworld", "rare"), 1, 0.0, "noctis ore where Mekanism's ores spawn (Evolved Mekanism)"),
    "dimensional_shard": ("ore", ("overworld", "rare"), 1, 0.0, "dimensional shard ore in the Overworld, Nether and "
                                                               "End (RFTools)"),
    "infused_diamond": ("crafted", 2.0, 2, 0.0, "a diamond and eight dimensional shards"),
    "lunar_sapphire": ("ore", ("moon", "uncommon"), 2, 0.0, "lunar sapphire shards on the Moon and in its bases, "
                                                            "polished with sandpaper (Northstar)"),
    "jade": ("ore", ("overworld", "uncommon"), 1, 0.0, "Goety's jade ore and shrine chests; Fossils' jade from Mayan "
                                                       "temples"),
    "awakened_emerald": ("crafted", 1.5, 1, 0.0, "an emerald in the cursed infuser, or emeralds and lapis"),
    "pristine_fire_gem": ("crafted", 2.5, 3, 0.0, "a crude gem from elemental shrine chests, crystallized twice with "
                                                  "fire"),
    "pristine_water_gem": ("crafted", 2.5, 3, 0.0, "a crude gem crystallized twice with water"),
    "pristine_earth_gem": ("crafted", 2.5, 3, 0.0, "a crude gem crystallized twice with earth"),
    "pristine_air_gem": ("crafted", 2.5, 3, 0.0, "a crude gem crystallized twice with air"),
    "ancient_crystal": ("crafted", 2.0, 1, 0.0, "crystal fragments from crystal zombies, amethyst and blaze powder"),
    "abyssal_dark_gem": ("crafted", 2.25, 2, 0.0, "an ancient crystal with dark essence (the Abyssologer and Ancient "
                                                  "Hero) and ethereal essence"),
    "spinel": ("ore", ("overworld", "uncommon"), 1, 0.0, "Overworld ore and trial vaults (Caverns & Chasms)"),
    "zirconia": ("chest", "overworld", 1, 0.0, "archaeology at forges, trial vaults and Mimes"),
    "turquoise": ("chest", "overworld", 1, 0.25, "trial vaults (and ominous ones)"),
    "scarab_gem": ("ore", ("overworld", "rare"), 1, 0.0, "a rare drop of fossil ore (Fossils and Archaeology)"),
}
DIFF_PARTS = {
    "durable_fabric": ("crafted", 1.0, 1, 0.0, "string and wool (Northstar)"),
    "dry_plant_fiber": ("crafted", 1.0, 1, 0.0, "bamboo, dried in a furnace or on a campfire"),
    "ectoplasm": ("chest", "overworld", 1, 0.0, "crypts, graveyards and dark manors (Goety)"),
    "savage_tooth": ("mob", "overworld", 1, 0.25, "Goety's hostile black wolves, and dark manor chests"),
    "venomous_fang": ("boss", ("overworld", 1, "Brood Mother"), 1, 0.0, "the Brood Mother (Goety)"),
    "pure_crystal": ("crafted", 2.5, 2, 0.0, "the four elemental crystals pure-infused into a diamond"),
    "anima_essence": ("crafted", 2.0, 1, 0.0, "Ars Nouveau's imbuement (Ars Elemental)"),
    "ethereal_essence": ("mob", "overworld", 1, 0.0, "Monster Plus' spectral skulls, glow skeletons and demon eyes"),
    "soulflame_powder": ("mob", "nether", 1, 0.0, "Monster Plus' soul"),
    "creeper_shard": ("mob", "overworld", 1, 0.75, "the Mutant Creeper"),
    "mutant_skeleton_bone": ("mob", "overworld", 1, 0.75, "the Mutant Skeleton"),
    "fur": ("mob", "overworld", 1, 0.0, "Naturalist's bears, lions, mammoths and capybaras"),
    "hide": ("mob", "overworld", 1, 0.0, "Naturalist's boars, elephants, rhinos and kangaroos"),
    "animal_tooth": ("mob", "overworld", 1, 0.25, "Naturalist's alligators, sharks, lions, snakes and tigers"),
    "zobster_claw": ("mob", "overworld", 1, 0.0, "Naturalist's zobsters"),
    "relic_scrap": ("ore", ("overworld", "common"), 1, 0.0, "fossil ore (Fossils and Archaeology)"),
    "tyrannosaurus_tooth": ("crafted", 2.0, 3, 0.0, "a T. rex cloned from fossil DNA, hatched, raised and killed"),
    "therizinosaurus_claws": ("crafted", 2.0, 3, 0.0, "a Therizinosaurus cloned, hatched and raised"),
    "penguin_feather": ("mob", "overworld", 1, 0.0, "Friends&Foes' penguins"),
    "barnacle_tooth": ("mob", "overworld", 1, 0.25, "Friends&Foes' barnacles (oceans)"),
    "wildfire_crown_fragment": ("boss", ("nether", 1, "Wildfire"), 1, 0.0, "the Wildfire, in bastions "
                                                                            "(Friends&Foes)"),
    "yak_hair": ("crafted", 1.0, 1, 0.0, "sheared from Environmental's yaks"),
    "artifact_shards": ("chest", "overworld", 1, 0.0, "brushed from sand and gravel (Better Archeology)"),
}
# materials each is made from, as in metal_difficulty.FROM
DIFF_FROM = {"enhanced_redstone_ingot": ["redstone_ingot"], "enhanced_ender_ingot": ["ender_ingot"],
             "the_ultimate": ["crystaltine", "enhanced_ender_ingot", "enhanced_redstone_ingot", "black_iron"],
             "pale_steel": ["cursed_metal"], "dark_alloy": ["cursed_metal"], "infused_diamond": ["dimensional_shard"],
             "abyssal_dark_gem": ["ancient_crystal", "ethereal_essence"]}
DIFF_MOD_ORDER = {
    "extendedcrafting": [["black_iron", "redstone_ingot"], ["ender_ingot"], ["enhanced_redstone_ingot"],
                         ["crystaltine", "enhanced_ender_ingot"], ["the_ultimate"]],
    "evolvedmekanism": [["refined_redstone"], ["better_gold"], ["plaslitherite"]],
    "megacells": [["sky_steel", "sky_bronze", "sky_osmium"]],
    "mekanismelements": [["beryllium"], ["refined_californium"]],
    "goety": [["cursed_metal"], ["pale_steel"], ["dark_alloy"]],
    "monsterplus": [["ancient_crystal"], ["abyssal_dark_gem"]],
}
DIM = {}
DIM_DANGER = {}
DIM_NAMES = {}
TIME = {"tyrannosaurus_tooth": (0.5, "cloning, incubating and raising a dinosaur takes several days"),
        "therizinosaurus_claws": (0.5, "cloning, incubating and raising a dinosaur takes several days")}
DANGER = {}


# ---------------------------------------------------------------------------------------------- the rest
MOD_NAMES = {EC: "Extended Crafting", EVM: "Evolved Mekanism", MEGA: "MEGA Cells", RFT: "RFTools Base",
             MEL: "Mekanism Elements", CN: "Create Nuclear", NS: "Northstar", GOE: "Goety", ELC: "ElementalCraft",
             ARE: "Ars Elemental", MP: "Monster Plus", MUT: "Mutant Monsters", GY: "The Graveyard",
             NAT: "Naturalist", CC: "Caverns & Chasms", FOS: "Fossils and Archaeology: Legacy", FF: "Friends&Foes",
             ENV: "Environmental", BA: "Better Archeology", MEG: "Megalo's AIO"}
SECTIONS = {"Tech mods": {EC, EVM, MEGA, RFT, MEL, CN, NS}, "Magic mods": {GOE, ELC, ARE},
            "Adventure and boss mods": {MP, MUT, GY},
            "Creatures, nature and vanilla": {NAT, CC, FOS, FF, ENV, BA}, "Ore mods": {MEG}}
SET_THEME = {
    "black_iron": "bulwark", "redstone_ingot": "energy", "ender_ingot": "ender", "enhanced_redstone_ingot": "energy",
    "enhanced_ender_ingot": "ender", "crystaltine": "star", "the_ultimate": "star", "refined_redstone": "energy",
    "better_gold": "fortune", "plaslitherite": "tech", "noctis_rozuli": "star", "sky_steel": "tech",
    "sky_bronze": "tech", "sky_osmium": "tech", "dimensional_shard": "void", "infused_diamond": "energy",
    "beryllium": "tech", "refined_californium": "energy", "thorium": "energy", "martian_steel": "sky",
    "lunar_sapphire": "sky", "cursed_metal": "soul", "pale_steel": "soul", "dark_alloy": "shadow", "jade": "verdant",
    "awakened_emerald": "soul", "pristine_fire_gem": "ember", "pristine_water_gem": "frost",
    "pristine_earth_gem": "verdant", "pristine_air_gem": "sky", "ancient_crystal": "star",
    "abyssal_dark_gem": "shadow", "dark_iron": "shadow", "spinel": "fortune", "zirconia": "fortune",
    "turquoise": "fortune", "necromium": "soul", "scarab_gem": "fortune", "cobalt": "tech", "chromium": "tech",
    "manganese": "bulwark", "molybdenum": "ember", "magnesium": "ember", "niobium": "energy", "hafnium": "bulwark",
    "rhodium": "fortune", "vanadium": "bulwark", "tantalum": "bulwark", "scandium": "sky",
}


def define_traits(trait, hook, reveal, crepair, ceffect, energy, TOOL, attr=None):
    """No new traits: every mod here gets traits that already work the way its items do."""


def gives(give):
    """Who gets which trait beyond the trait sets above."""
