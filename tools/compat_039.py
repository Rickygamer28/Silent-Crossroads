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
REP, DNL = "replication", "dungeonnowloading"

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
# 0.39, second pass: Replication's ore metal, and the rest of Megalo's AIO base metals (potassium is left out: its ore
# never generates)
METALS["replica"] = ("Replica", "replication", 0xFF2D3743, 1.5, None, ["malleable", "sturdy"], 1200,
                     {"block": "replication:replica_block", "raw": "replication:raw_replica"})
INGOT["replica"] = "replication:replica_ingot"
MEGALO_MORE = {
    # Overworld
    "antimony": ("Antimony", 0xFF747885, "hard", ["hard", "brittle"]),
    "cadmium": ("Cadmium", 0xFFBB5B5B, "soft", ["soft", "malleable"]),
    "calcium": ("Calcium", 0xFFBEC0B9, "light", ["light", "brittle"]),
    "gallium": ("Gallium", 0xFFD98F9A, "soft", ["soft", "malleable"]),
    "ruthenium": ("Ruthenium", 0xFFB96B79, "hard", ["hard", "lustrous"]),
    "silicon": ("Silicon", 0xFF545353, None, ["brittle", "refractive"]),
    "sodium": ("Sodium", 0xFF778568, "soft", ["light", "flammable"]),
    "thallium": ("Thallium", 0xFF855B3C, "heavy", ["soft", "heavy"]),
    "zirconium": ("Zirconium", 0xFFA4A72D, None, ["sturdy", "heat_resistant"]),
    # Nether
    "arsenic": ("Arsenic", 0xFF918E71, "hard", ["brittle", "hard"]),
    "barium": ("Barium", 0xFF7A8A88, "heavy", ["heavy", "soft"]),
    "caesium": ("Caesium", 0xFF779970, "soft", ["light", "soft"]),
    "germanium": ("Germanium", 0xFF8598A0, None, ["sturdy", "refractive"]),
    "indium": ("Indium", 0xFF6576A1, "soft", ["soft", "malleable"]),
    "phosphorus": ("Phosphorus", 0xFF7E5354, "light", ["flammable", "light"]),
    "rhenium": ("Rhenium", 0xFF9C32D0, "heavy", ["heavy", "heat_resistant"]),
    "selenium": ("Selenium", 0xFF2F807E, None, ["refractive", "brittle"]),
    "technetium": ("Technetium", 0xFF57B88C, "heavy", ["heavy", "sturdy"]),
    "tellurium": ("Tellurium", 0xFF754180, "hard", ["brittle", "hard"]),
    # End
    "lithium": ("Lithium", 0xFF705B64, "light", ["light", "malleable"]),
    "rubidium": ("Rubidium", 0xFF9484C7, "soft", ["light", "soft"]),
    "strontium": ("Strontium", 0xFF41287F, "light", ["light", "sturdy"]),
    "yttrium": ("Yttrium", 0xFFF7D860, None, ["sturdy", "lustrous"]),
}
MEGALO_DIM = {**{m: "overworld" for m in ("antimony", "cadmium", "calcium", "gallium", "ruthenium", "silicon", "sodium",
                                         "thallium", "zirconium")},
              **{m: "nether" for m in ("arsenic", "barium", "caesium", "germanium", "indium", "phosphorus", "rhenium",
                                      "selenium", "technetium", "tellurium")},
              **{m: "end" for m in ("lithium", "rubidium", "strontium", "yttrium")}}
for _m, (_n, _c, _s, _t) in MEGALO_MORE.items():
    _d = {"overworld": 1.0, "nether": 2.0, "end": 3.0}[MEGALO_DIM[_m]]
    METALS[_m] = (_n, MEG, _c, _d, _s, _t, 1400, {"ingot": f"{MEG}:{_m}_ingot", "nugget": f"{MEG}:{_m}_nugget",
                                                 "block": f"{MEG}:{_m}_block", "raw": f"{MEG}:raw_{_m}"})

# Megalo's AIO tags none of its items, so its common metals didn't count as the materials Silent Gear and Crossroads
# already have: joined here to the tags those materials take (Megalo's name -> the tag's)
MEGALO_JOIN = {"aluminium": "aluminum", "beryllium": "beryllium", "bismuth": "bismuth", "iridium": "iridium",
               "lead": "lead", "nickel": "nickel", "osmium": "osmium", "palladium": "palladium",
               "platinum": "platinum", "silver": "silver", "tin": "tin", "titanium": "titanium",
               "tungsten": "tungsten", "zinc": "zinc"}

# Megalo's AIO alloys (tools/megalo_alloys.json, read from its jar: each alloy's dust recipe, in dusts of each metal).
# Nine metal dusts make one alloy dust, nine of those a nugget, nine nuggets an ingot. The ones Silent Gear or Crossroads
# already has (steel, bronze, brass, electrum, invar, nichrome...) join that material's tag instead; the two potassium
# alloys are left out, since potassium ore never generates
import json as _json  # noqa: E402
import os as _os  # noqa: E402

MEGALO_ALLOYS = _json.load(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "megalo_alloys.json")))
ALLOY_JOIN = {"au_electrum": "electrum", "cr_nichrome": "nichrome", "cu_brass": "brass", "cu_bronze": "bronze",
              "cu_constantan": "constantan", "fe_cast_iron": "cast_iron", "fe_invar": "invar", "fe_kanthal": "kanthal",
              "fe_stainless_steel": "stainless_steel", "fe_steel": "steel", "fe_wrought_iron": "wrought_iron",
              "ni_cupronickel": "cupronickel", "sn_pewter": "pewter"}
ALLOY_SKIP = {"k_kli", "k_nak"}
# the base element of each family (Megalo's prefix): two Silent Gear traits and how the metal feels
FAMILY = {"ag": (["lustrous", "malleable"], "soft"), "al": (["light", "malleable"], "light"),
          "au": (["soft", "lustrous"], "soft"), "be": (["light", "sturdy"], "light"),
          "bi": (["brittle", "lustrous"], None), "co": (["hard", "malleable"], "hard"),
          "cr": (["sturdy", "lustrous"], "hard"), "cu": (["malleable", "soft"], "soft"),
          "fe": (["sturdy", "hard"], "hard"), "ga": (["soft", "malleable"], "soft"),
          "hg": (["soft", "refractive"], "soft"), "mg": (["light", "flammable"], "light"),
          "mn": (["hard", "brittle"], "hard"), "ni": (["sturdy", "malleable"], None),
          "pb": (["heavy", "soft"], "heavy"), "rh": (["lustrous", "refractive"], None),
          "sc": (["light", "sturdy"], "light"), "sn": (["soft", "malleable"], "soft"),
          "ti": (["light", "sturdy"], "light"), "zr": (["sturdy", "heat_resistant"], None)}
# what each ingredient metal adds (its Crossroads trait)
ELEMENT_TRAIT = {
    "iron": "ironclad", "copper": "conductive", "gold": "gilded", "silver": "lunar", "nickel": "dense",
    "tin": "insulated", "aluminium": "swiftness", "titanium": "bulwark", "tungsten": "heavy_blow",
    "lead": "radiation_shield", "zinc": "hardy", "bismuth": "prismatic", "platinum": "gilded",
    "palladium": "polished", "beryllium": "radiation_shield", "cinnabar": "quicksilver", "coal": "kindling",
    "fe_steel": "ironclad", "cu_bronze": "bulwark", "cu_brass": "clockwork", "cu_bell_metal": "resonance",
    "fe_pig_iron": "ironclad", "cobalt": "frenzy", "chromium": "polished", "manganese": "heavy_blow",
    "molybdenum": "searing", "magnesium": "kindling", "niobium": "conductive", "hafnium": "radiation_shield",
    "rhodium": "gilded", "vanadium": "ironclad", "tantalum": "bulwark", "scandium": "swiftness",
    "antimony": "dense", "cadmium": "radiation_shield", "calcium": "hardy", "gallium": "heat_sink",
    "ruthenium": "polished", "silicon": "solar_cell", "sodium": "kindling", "thallium": "venomous",
    "zirconium": "fireproof_core", "arsenic": "venomous", "barium": "luminous", "caesium": "chronal",
    "germanium": "conductive", "indium": "insulated", "phosphorus": "fluorescent", "rhenium": "searing",
    "selenium": "radiant", "technetium": "fission_core", "tellurium": "thermocouple", "lithium": "power_core",
    "rubidium": "static_discharge", "strontium": "starlit", "yttrium": "overclocked",
}
ELEMENT_THEME = {"ironclad": "bulwark", "conductive": "energy", "gilded": "fortune", "lunar": "star", "dense": "bulwark",
                 "insulated": "tech", "swiftness": "sky", "bulwark": "bulwark", "heavy_blow": "bulwark",
                 "radiation_shield": "energy", "hardy": "bulwark", "prismatic": "star", "polished": "fortune",
                 "quicksilver": "tech", "kindling": "ember", "clockwork": "tech", "resonance": "tech",
                 "frenzy": "blood", "searing": "ember", "heat_sink": "frost", "solar_cell": "energy",
                 "venomous": "shadow", "fireproof_core": "ember", "luminous": "star", "chronal": "energy",
                 "fluorescent": "ember", "radiant": "star", "fission_core": "energy", "thermocouple": "tech",
                 "power_core": "energy", "static_discharge": "energy", "starlit": "star", "overclocked": "tech"}
# Silent Gear's and other mods' metals the alloys use, which have no Crossroads difficulty of their own
BASE_DIFFICULTY = {"iron": 1.0, "copper": 1.0, "coal": 1.0, "gold": 1.25, "silver": 1.25, "nickel": 1.25,
                   "tin": 1.25, "lead": 1.25, "zinc": 1.25, "aluminium": 1.25, "bismuth": 1.25, "cinnabar": 1.25,
                   "osmium": 1.25, "beryllium": 2.0, "platinum": 2.0, "palladium": 1.5, "titanium": 2.0,
                   "tungsten": 2.0, "fe_steel": 1.5, "cu_bronze": 1.25, "cu_brass": 1.25}


def alloy_id(a):
    return a.split("_", 1)[1]


def alloy_parts(a):
    """The alloy's ingredient metals, most dusts first (the family's own metal and water bottles aside)."""
    dust = MEGALO_ALLOYS[a]["dust"]
    return [m for m, _ in sorted(dust.items(), key=lambda kv: -kv[1]) if m not in ("potion", "gunpowder")]


ALLOY_DIFF = {}
for _a in MEGALO_ALLOYS:
    if _a in ALLOY_JOIN or _a in ALLOY_SKIP:
        continue
    _fam = _a.split("_", 1)[0]
    _parts = alloy_parts(_a)
    # Silent Gear's and other mods' metals by the table above; the Megalo metals listed here and the alloys made of
    # other alloys add theirs through DIFF_FROM (below)
    _known = [BASE_DIFFICULTY.get(p, 1.25) for p in _parts if p not in METALS and p not in MEGALO_ALLOYS]
    _seed = [METALS[p][3] for p in _parts if p in METALS] + [ALLOY_DIFF.get(p, 1.25) for p in _parts
                                                             if p in MEGALO_ALLOYS]
    ALLOY_BASE = globals().setdefault("ALLOY_BASE", {})
    ALLOY_BASE[_a] = max(_known + [1.0])
    _d = max(_known + _seed + [1.0])
    ALLOY_DIFF[_a] = _d
    _traits, _style = FAMILY[_fam]
    METALS[alloy_id(_a)] = (MEGALO_ALLOYS[_a]["name"], MEG, int(MEGALO_ALLOYS[_a]["color"], 16), _d + 0.25, _style,
                            list(_traits), 1400, {"ingot": f"{MEG}:{_a}_ingot", "nugget": f"{MEG}:{_a}_nugget",
                                                  "block": f"{MEG}:{_a}_block"})


def alloy_traits(a):
    """The family's two traits, then the Crossroads traits of its main other ingredient and of its rarest one (the
    small additions are what set similar alloys apart: phosphor bronze from silicon bronze)."""
    fam = a.split("_", 1)[0]
    own = {"ag": "silver", "al": "aluminium", "au": "gold", "be": "beryllium", "bi": "bismuth", "co": "cobalt",
           "cr": "chromium", "cu": "copper", "fe": "iron", "ga": "gallium", "hg": "cinnabar", "mg": "magnesium",
           "mn": "manganese", "ni": "nickel", "pb": "lead", "rh": "rhodium", "sc": "scandium", "sn": "tin",
           "ti": "titanium", "zr": "zirconium"}[fam]
    found = []
    for p in alloy_parts(a):  # most dusts first
        t = ELEMENT_TRAIT.get(p)
        if p != own and t and f"sc:{t}" not in found:
            found.append(f"sc:{t}")
    if not found:
        return FAMILY[fam][0] + [f"sc:{ELEMENT_TRAIT[own]}"]
    extra = [found[0]] + ([found[-1]] if len(found) > 1 else [])
    return FAMILY[fam][0] + extra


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
    # second pass
    "durite": ("Durite", DNL, 0xFF5B808F, 2.5, None, ["lustrous", "renew"], [f"{DNL}:durite"], None),
    "spawner_fragment": ("Spawner Fragment", DNL, 0xFF3A4256, 2.0, "heavy", ["sturdy", "heavy"],
                         [f"{DNL}:spawner_fragment"], "silentcrossroads:materials/spawner_fragment"),
    "concentrated_emerald": ("Concentrated Emerald", GOE, 0xFF63CEA3, 2.0, None, ["lustrous", "lucky"],
                             [f"{GOE}:soul_emerald"], None),
    "ruby_of_souls": ("Ruby of Souls", GOE, 0xFFB4161E, 3.5, None, ["mighty", "lustrous"], [f"{GOE}:soul_ruby"], None),
    "forbidden_fragment": ("Forbidden Fragment", GOE, 0xFFB998C9, 3.0, None, ["cursed", "refractive"],
                           [f"{GOE}:forbidden_fragment"], None),
    "heart_of_the_night": ("Heart of the Night", GOE, 0xFF63C419, 3.0, None, ["lustrous", "refractive"],
                           [f"{GOE}:heart_of_the_night"], None),
}
GEM_CATS = {"spawner_fragment": ("metal",)}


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
            tag=tag, cats=GEM_CATS.get(mid, ("gem",)))

    def join(tag, *items):
        GEM_TAGS.setdefault(tag, [])
        GEM_TAGS[tag] += [i for i in items if i not in GEM_TAGS[tag]]

    for meg, t in MEGALO_JOIN.items():
        join(f"c:ingots/{t}", f"{MEG}:{meg}_ingot")
        join(f"c:nuggets/{t}", f"{MEG}:{meg}_nugget")
        join(f"c:storage_blocks/{t}", f"{MEG}:{meg}_block")
        join(f"c:raw_materials/{t}", f"{MEG}:raw_{meg}")
        join(f"c:storage_blocks/raw_{t}", f"{MEG}:raw_{meg}_block")
    for a, t in ALLOY_JOIN.items():
        join(f"c:ingots/{t}", f"{MEG}:{a}_ingot")
        join(f"c:nuggets/{t}", f"{MEG}:{a}_nugget")
        join(f"c:storage_blocks/{t}", f"{MEG}:{a}_block")
        join(f"c:dusts/{t}", f"{MEG}:{a}_dust")
    # Megalo's cinnabar comes as an "ingot"; it is the same cinnabar the existing gem material takes
    join("c:gems/cinnabar", f"{MEG}:cinnabar_ingot")
    join("c:raw_materials/cinnabar", f"{MEG}:raw_cinnabar")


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
    # second pass: Replication, Dungeon Now Loading, Goety
    ("replica", {"main": ["malleable", "sturdy", "sc:mimic"]}),
    ("spawner_fragment", {"main": ["sturdy", "heavy", "sc:monstrous_charge"]}),
    ("durite", {"main": ["lustrous", "renew", "sc:experience_mend"], "setting": ["renew", "lucky"]}),
    ("concentrated_emerald", {"main": ["lustrous", "lucky", "sc:soul_harvest", "sc:soul_siphon"],
                              "setting": ["lucky", "mighty"]}),
    ("ruby_of_souls", {"main": ["mighty", "lustrous", "sc:soul_reaping", "sc:life_tithe"],
                       "setting": ["mighty", "lucky"]}),
    ("forbidden_fragment", {"main": ["cursed", "refractive", "sc:forgotten_wrath"], "setting": ["cursed", "mighty"]}),
    ("heart_of_the_night", {"main": ["lustrous", "refractive", "sc:lunar", "sc:shade"],
                            "setting": ["sc:lunar", "lucky"]}),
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
    ("antimony", {"main": ["hard", "brittle", "sc:dense"]}),
    ("cadmium", {"main": ["soft", "malleable", "sc:radiation_shield"]}),
    ("calcium", {"main": ["light", "brittle", "sc:hardy"]}),
    ("gallium", {"main": ["soft", "malleable", "sc:heat_sink"]}),
    ("ruthenium", {"main": ["hard", "lustrous", "sc:polished"]}),
    ("silicon", {"main": ["brittle", "refractive", "sc:solar_cell"]}),
    ("sodium", {"main": ["light", "flammable", "sc:kindling"]}),
    ("thallium", {"main": ["soft", "heavy", "sc:venomous"]}),
    ("zirconium", {"main": ["sturdy", "heat_resistant", "sc:fireproof_core"]}),
    ("arsenic", {"main": ["brittle", "hard", "sc:venomous"]}),
    ("barium", {"main": ["heavy", "soft", "sc:luminous"]}),
    ("caesium", {"main": ["light", "soft", "sc:chronal"]}),
    ("germanium", {"main": ["sturdy", "refractive", "sc:conductive"]}),
    ("indium", {"main": ["soft", "malleable", "sc:insulated"]}),
    ("phosphorus", {"main": ["flammable", "light", "sc:fluorescent"]}),
    ("rhenium", {"main": ["heavy", "heat_resistant", "sc:searing"]}),
    ("selenium", {"main": ["refractive", "brittle", "sc:radiant"]}),
    ("technetium", {"main": ["heavy", "sturdy", "sc:fission_core"]}),
    ("tellurium", {"main": ["brittle", "hard", "sc:thermocouple"]}),
    ("lithium", {"main": ["light", "malleable", "sc:power_core"]}),
    ("rubidium", {"main": ["light", "soft", "sc:static_discharge"]}),
    ("strontium", {"main": ["light", "sturdy", "sc:starlit"]}),
    ("yttrium", {"main": ["sturdy", "lustrous", "sc:overclocked"]}),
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
# second pass
P.update({
    # ---- Evolved Mekanism: the alloys past Mekanism's atomic alloy (coatings, like Mekanism's)
    "hypercharged_alloy": ("Hypercharged Alloy", 0xFF19B023, ["metal", "advanced"], [f"{EVM}:alloy_hypercharged"], "L",
                           {"coating": ["sturdy", "hard", "sc:overcharge"]}),
    "subatomic_alloy": ("Subatomic Alloy", 0xFFC578C4, ["metal", "advanced"], [f"{EVM}:alloy_subatomic"], "L",
                        {"coating": ["hard", "mighty", "sc:quantum_shift"]}),
    "singular_alloy": ("Singular Alloy", 0xFFEBCC59, ["metal", "advanced"], [f"{EVM}:alloy_singular"], "L",
                       {"coating": ["mighty", "lustrous", "sc:collapsing_star"]}),
    "exoversal_alloy": ("Exoversal Alloy", 0xFF8A8988, ["metal", "advanced"], [f"{EVM}:alloy_exoversal"], "L",
                        {"coating": ["mighty", "sturdy", "sc:event_horizon"]}),
    # ---- Dungeon Now Loading: the Hollow's soul cloth, woven into soul silk
    "soul_cloth": ("Soul Cloth", 0xFF7E6E85, ["cloth", "intermediate"], [f"{DNL}:soul_cloth"], "M",
                   {"binding": ["light", "flexible"], "lining": ["light", "flexible"]}),
    "soul_silk": ("Soul Silk", 0xFF73647A, ["cloth", "intermediate"], [f"{DNL}:soul_silk"], "M",
                  {"cord": [], "binding": ["sc:soul_binding", "flexible"], "lining": ["light", "flexible"]}),
    # ---- Goety: essence of shadow (wights) and the ritual fabrics
    "shadow_essence": ("Essence of Shadow", 0xFF2A2A30, ["organic", "intermediate"], [f"{GOE}:shadow_essence"], "M",
                       {"coating": ["sc:shade", "cursed"]}),
    "dark_fabric": ("Dark Fabric", 0xFF3A3634, ["cloth", "basic"], [f"{GOE}:dark_fabric"], "E",
                    {"binding": ["flexible"], "lining": ["sc:shade", "flexible"]}),
    "spirit_fabric": ("Spirit Fabric", 0xFF4A6B78, ["cloth", "basic"], [f"{GOE}:spirit_fabric"], "E",
                      {"binding": ["flexible", "light"], "lining": ["light", "flexible"]}),
    "magic_fabric": ("Magic Fabric", 0xFFAB7A33, ["cloth", "basic"], [f"{GOE}:magic_fabric"], "E",
                     {"binding": ["flexible", "lustrous"], "grip": ["flexible"]}),
    "occult_fabric": ("Occult Fabric", 0xFF563A60, ["cloth", "basic"], [f"{GOE}:occult_fabric"], "E",
                      {"binding": ["flexible", "cursed"], "grip": ["flexible"]}),
    "chill_fabric": ("Chill Fabric", 0xFF354069, ["cloth", "basic"], [f"{GOE}:chill_fabric"], "E",
                     {"binding": ["flexible"], "lining": ["sc:frostproof", "flexible"]}),
    "gale_fabric": ("Gale Fabric", 0xFF4C6238, ["cloth", "basic"], [f"{GOE}:gale_fabric"], "E",
                    {"binding": ["flexible", "light"], "lining": ["light", "flexible"]}),
    "unholy_fabric": ("Unholy Fabric", 0xFF4A2A2E, ["cloth", "advanced"], [f"{GOE}:unholy_fabric"], "L",
                      {"binding": ["flexible", "fireproof"], "lining": ["fireproof", "flexible"]}),
    # ---- Monster Plus
    "ancient_crystal_fragment": ("Ancient Crystal Fragment", 0xFF6A1A55, ["gem", "intermediate"],
                                 [f"{MP}:crystal_shard"], "M", {"setting": ["lucky", "refractive"]}),
    "dark_essence": ("Dark Essence", 0xFF3D3563, ["organic", "intermediate"], [f"{MP}:dark_essence"], "M",
                     {"coating": ["cursed", "sc:dread"]}),
    # ---- Naturalist
    "antler": ("Antler", 0xFFA08B6C, ["organic", "intermediate"], [f"{NAT}:antler"], "E",
               {"tip": ["sharp", "sc:antler_charge"]}),
    "stingray_stinger": ("Stingray Stinger", 0xFFB4AF9C, ["organic", "intermediate"], [f"{NAT}:stingray_stinger"],
                         "M", {"tip": ["venom", "sc:paralyzing_sting"]}),
    # ---- Caverns & Chasms
    "unicorn_horn": ("Unicorn Horn", 0xFF9E98A3, ["organic", "advanced"], [f"{CC}:unicorn_horn"], "M",
                     {"tip": ["sharp", "sc:radiant"]}),
    "bejeweled_pearl": ("Bejeweled Pearl", 0xFF97578B, ["gem", "intermediate"], [f"{CC}:bejeweled_pearl"], "M",
                        {"setting": ["lucky", "sc:chorus_hop"]}),
    "tinplate": ("Tinplate", 0xFFA8945F, ["metal", "basic"], [f"{CC}:tinplate"], "E",
                 {"coating": ["sturdy", "malleable"]}),
    # ---- ElementalCraft: inert crystal ore, infused with each element; the pure crystal chiseled into shards
    "inert_crystal": ("Inert Crystal", 0xFFAAAAAA, ["gem", "basic"], [f"{ELC}:inert_crystal"], "E",
                      {"setting": ["lucky"]}),
    "fire_crystal": ("Fire Crystal", 0xFFCA6A5A, ["gem", "basic"], [f"{ELC}:firecrystal"], "E",
                     {"setting": ["fiery", "lucky"]}),
    "water_crystal": ("Water Crystal", 0xFF7183B7, ["gem", "basic"], [f"{ELC}:watercrystal"], "E",
                      {"setting": ["aquatic", "lucky"]}),
    "earth_crystal": ("Earth Crystal", 0xFF6FB88A, ["gem", "basic"], [f"{ELC}:earthcrystal"], "E",
                      {"setting": ["sturdy", "lucky"]}),
    "air_crystal": ("Air Crystal", 0xFFC8CA88, ["gem", "basic"], [f"{ELC}:aircrystal"], "E",
                    {"setting": ["light", "lucky"]}),
    "pristine_shard": ("Pristine Shard", 0xFFB6B2AE, ["gem", "intermediate"], [f"{ELC}:pristine_shard"], "M",
                       {"setting": ["lucky", "lustrous", "sc:prismatic"]}),
    # ---- RFTools Base
    "infused_ender_pearl": ("Infused Ender Pearl", 0xFF5BA199, ["gem", "intermediate"], [f"{RFT}:infused_enderpearl"],
                            "M", {"setting": ["sc:ender_pocket", "lucky"]}),
})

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
    "replica": ("ore", ("overworld", "uncommon"), 1, 0.0, "deepslate ore (Replication)"),
    **{_m: ("ore", (_dim, "uncommon"), 1, 0.0, f"{_dim.title()} ore (Megalo's AIO)") for _m, _dim in MEGALO_DIM.items()},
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
    "durite": ("chest", "overworld", 1, 0.0, "durite clusters in Dungeon Now Loading's dungeons, then from diamond ore "
                                            "with a mendstone pickaxe"),
    "spawner_fragment": ("crafted", 2.0, 1, 0.0, "3 to 5 from every broken spawner (dungeons, mineshafts), and the "
                                                 "Chaos Spawner"),
    "concentrated_emerald": ("crafted", 1.75, 2, 0.0, "eight awakened emeralds around an empty focus"),
    "ruby_of_souls": ("boss", ("overworld", 2, "Vizier"), 1, 0.0, "the Vizier (Goety)"),
    "forbidden_fragment": ("chest", "overworld", 1, 0.25, "crypt tombs and ancient cities, and the Apostle"),
    "heart_of_the_night": ("crafted", 2.5, 2, 0.0, "a necroturgy ritual: phantom membranes and a concentrated emerald"),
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
    "hypercharged_alloy": ("machine", 2.75, 1, 0.0, "atomic alloy infused with uranium"),
    "subatomic_alloy": ("machine", 3.75, 1, 0.0, "hypercharged alloy nucleosynthesized with antimatter"),
    "singular_alloy": ("machine", 3.75, 1, 0.0, "subatomic alloy infused with better gold"),
    "exoversal_alloy": ("machine", 4.0, 1, 0.0, "singular alloy infused with plaslitherite"),
    "soul_cloth": ("mob", "overworld", 1, 0.5, "the Hollow, only when killed by a potion (Dungeon Now Loading)"),
    "soul_silk": ("crafted", 1.0, 2, 0.0, "soul cloth and string"),
    "shadow_essence": ("mob", "overworld", 1, 0.25, "Goety's wights"),
    "dark_fabric": ("crafted", 1.0, 1, 0.0, "string, lapis and amethyst"),
    "spirit_fabric": ("crafted", 1.0, 1, 0.0, "string, lapis and ectoplasm"),
    "magic_fabric": ("crafted", 1.0, 1, 0.0, "string, lapis and gold"),
    "occult_fabric": ("crafted", 1.0, 1, 0.0, "string, lapis and a fermented spider eye"),
    "chill_fabric": ("crafted", 1.25, 1, 0.0, "string, lapis and blue ice"),
    "gale_fabric": ("crafted", 1.0, 1, 0.0, "string, lapis and jade"),
    "unholy_fabric": ("crafted", 2.75, 2, 0.0, "a Nether ritual with pure unholy blood"),
    "ancient_crystal_fragment": ("mob", "overworld", 1, 0.0, "crystal zombies and the Abyssologer (Monster Plus)"),
    "dark_essence": ("mob", "overworld", 1, 0.5, "the Abyssologer and the Ancient Hero (Monster Plus)"),
    "antler": ("mob", "overworld", 1, 0.0, "Naturalist's deer and moose"),
    "stingray_stinger": ("mob", "overworld", 1, 0.0, "Naturalist's rays"),
    "unicorn_horn": ("crafted", 2.0, 2, 0.0, "eight turquoise around an end rod"),
    "bejeweled_pearl": ("crafted", 1.75, 2, 0.0, "an ender pearl set with four spinel; also in vaults"),
    "tinplate": ("crafted", 1.25, 1, 0.0, "tin and honeycomb"),
    "inert_crystal": ("ore", ("overworld", "common"), 1, 0.0, "inert crystal ore (ElementalCraft)"),
    "fire_crystal": ("crafted", 1.5, 2, 0.0, "an inert crystal infused with fire"),
    "water_crystal": ("crafted", 1.5, 2, 0.0, "an inert crystal infused with water"),
    "earth_crystal": ("crafted", 1.5, 2, 0.0, "an inert crystal infused with earth"),
    "air_crystal": ("crafted", 1.5, 2, 0.0, "an inert crystal infused with air"),
    "pristine_shard": ("crafted", 2.5, 2, 0.0, "a pure crystal split with a chisel"),
    "infused_ender_pearl": ("crafted", 1.5, 2, 0.0, "an ender pearl ringed with eight dimensional shards"),
}
# materials each is made from, as in metal_difficulty.FROM
DIFF_FROM = {"enhanced_redstone_ingot": ["redstone_ingot"], "enhanced_ender_ingot": ["ender_ingot"],
             "the_ultimate": ["crystaltine", "enhanced_ender_ingot", "enhanced_redstone_ingot", "black_iron"],
             "pale_steel": ["cursed_metal"], "dark_alloy": ["cursed_metal"], "infused_diamond": ["dimensional_shard"],
             "abyssal_dark_gem": ["ancient_crystal", "ethereal_essence"],
             "hypercharged_alloy": ["atomic_alloy"], "subatomic_alloy": ["hypercharged_alloy"],
             "singular_alloy": ["subatomic_alloy", "better_gold"], "exoversal_alloy": ["singular_alloy", "plaslitherite"],
             "soul_silk": ["soul_cloth"], "spirit_fabric": ["ectoplasm"], "gale_fabric": ["jade"],
             "concentrated_emerald": ["awakened_emerald"], "heart_of_the_night": ["concentrated_emerald"],
             "unicorn_horn": ["turquoise"], "bejeweled_pearl": ["spinel"],
             "fire_crystal": ["inert_crystal"], "water_crystal": ["inert_crystal"], "earth_crystal": ["inert_crystal"],
             "air_crystal": ["inert_crystal"], "pristine_shard": ["pure_crystal"],
             "infused_ender_pearl": ["dimensional_shard"]}
DIFF_MOD_ORDER = {
    "extendedcrafting": [["black_iron", "redstone_ingot"], ["ender_ingot"], ["enhanced_redstone_ingot"],
                         ["crystaltine", "enhanced_ender_ingot"], ["the_ultimate"]],
    "evolvedmekanism": [["refined_redstone"], ["better_gold"], ["plaslitherite"]],
    "evolvedmekanism_alloys": [["hypercharged_alloy"], ["subatomic_alloy"], ["singular_alloy"], ["exoversal_alloy"]],
    "dungeonnowloading": [["soul_cloth"], ["soul_silk"]],
    "megacells": [["sky_steel", "sky_bronze", "sky_osmium"]],
    "mekanismelements": [["beryllium"], ["refined_californium"]],
    "goety": [["cursed_metal"], ["pale_steel"], ["dark_alloy"]],
    "goety_emeralds": [["awakened_emerald"], ["concentrated_emerald"], ["heart_of_the_night"]],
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
             ENV: "Environmental", BA: "Better Archeology", MEG: "Megalo's AIO", REP: "Replication",
             DNL: "Dungeon Now Loading"}
SECTIONS = {"Tech mods": {EC, EVM, MEGA, RFT, MEL, CN, NS, REP}, "Magic mods": {GOE, ELC, ARE},
            "Adventure and boss mods": {MP, MUT, GY, DNL},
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
    "replica": "tech", "spawner_fragment": "soul", "durite": "fortune", "concentrated_emerald": "soul",
    "ruby_of_souls": "blood", "forbidden_fragment": "void", "heart_of_the_night": "shadow",
    "antimony": "bulwark", "cadmium": "energy", "calcium": "bulwark", "gallium": "frost", "ruthenium": "fortune",
    "silicon": "tech", "sodium": "ember", "thallium": "shadow", "zirconium": "ember", "arsenic": "shadow",
    "barium": "ember", "caesium": "energy", "germanium": "tech", "indium": "tech", "phosphorus": "ember",
    "rhenium": "ember", "selenium": "star", "technetium": "energy", "tellurium": "tech", "lithium": "energy",
    "rubidium": "void", "strontium": "star", "yttrium": "star",
}


def define_traits(trait, hook, reveal, crepair, ceffect, energy, TOOL, attr=None):
    """No new traits: every mod here gets traits that already work the way its items do."""


def gives(give):
    """Who gets which trait beyond the trait sets above."""


# ---------------------------------------------------------------------------------------------- Megalo's alloys
for _a, _d in ALLOY_DIFF.items():
    _id = alloy_id(_a)
    _tr = alloy_traits(_a)
    MAIN_SETS.append((_id, {"main": _tr}))
    SET_THEME[_id] = ELEMENT_THEME.get(_tr[2][3:], "tech")
    _dust = MEGALO_ALLOYS[_a]["dust"]
    DIFF_METALS[_id] = ("crafted", ALLOY_BASE[_a], 2, 0.0, "alloy dust of " + ", ".join(
        f"{n} {m.split('_', 1)[1] if '_' in m and m.split('_', 1)[0] in FAMILY else m}"
        for m, n in sorted(_dust.items(), key=lambda kv: -kv[1]) if m not in ("potion", "gunpowder"))
        + " dust, nine to a nugget (Megalo's AIO)")
    _from = [p if p in METALS else alloy_id(p) for p in alloy_parts(_a)
             if p in METALS or (p in MEGALO_ALLOYS and p in ALLOY_DIFF)]
    if _from:
        DIFF_FROM[_id] = _from


# ---------------------------------------------------------------------------------------------- 0.39, third pass
# Every mod in the pack checked (2026-12-31) for items that drop from mobs, ores, chests or archaeology, or carry a
# material tag, are used in recipes, and no material takes yet
MI, ES, ELP, INF, BUD = "modern_industrialization", "eternal_starlight", "enigmaticlegacyplus", "infinity", "buddycards"
AET, DAE, EXU, PMW, OCC, EID = ("aether", "deep_aether", "excessive_utilities", "productivemetalworks", "occultism",
                               "eidolon_repraised")
PAS, AST, IAF, HYA, AM, IFO, NEV, CAT, BOT, EMB, THA, TIDE = (
    "pastel", "astralsorcery", "iceandfire", "hybrid_aquatic", "alexsmobs", "industrialforegoing", "neovitae",
    "cataclysm", "botania", "embers", "thaumaturge", "tide")

for _m, _v in {
    "annealed_copper": ("Annealed Copper", MI, 0xFFC3784B, 1.75, "soft", ["malleable", "soft"], 1100,
                        {"nugget": f"{MI}:annealed_copper_nugget", "block": f"{MI}:annealed_copper_block"}),
    "blastproof_alloy": ("Blastproof Alloy", MI, 0xFF3E392C, 4.0, "hard", ["sturdy", "hard"], 1700, {}),
    "plutonium": ("Plutonium", MI, 0xFFA813B3, 4.0, "heavy", ["heavy", "mighty"], 1500,
                  {"nugget": f"{MI}:plutonium_nugget", "block": f"{MI}:plutonium_block"}),
    "uranium_235": ("Uranium-235", MI, 0xFFB21342, 3.0, "heavy", ["heavy", "malleable"], 1400,
                    {"nugget": f"{MI}:uranium_235_nugget", "block": f"{MI}:uranium_235_block"}),
    "uranium_238": ("Uranium-238", MI, 0xFF419126, 2.5, "heavy", ["heavy", "sturdy"], 1400,
                    {"nugget": f"{MI}:uranium_238_nugget", "block": f"{MI}:uranium_238_block"}),
    "oxidized_golem_steel": ("Oxidized Golem Steel", ES, 0xFF4A484B, 3.5, "heavy", ["sturdy", "heavy"],
                             1600, {"nugget": f"{ES}:oxidized_golem_steel_nugget",
                                    "block": f"{ES}:oxidized_golem_steel_block"}),
    "unrealium": ("Unrealium", ES, 0xFF70418A, 4.25, None, ["mighty", "refractive"], 1800,
                  {"nugget": f"{ES}:unrealium_nugget", "block": f"{ES}:unrealium_block"}),
    "starlight_ingot": ("Starlight Ingot", ELP, 0xFF8F96B5, 4.25, "light", ["light", "lustrous"], 1700,
                        {"ingot": f"{ELP}:starlight_ingot", "block": f"{ELP}:starlight_block"}),
    "shiny_meat": ("Shiny Meat", PMW, 0xFFD2995B, 1.25, "soft", ["soft", "lustrous"], 900, {}),
}.items():
    METALS[_m] = _v
INGOT.update({"annealed_copper": f"{MI}:annealed_copper_ingot", "blastproof_alloy": f"{MI}:blastproof_alloy_ingot",
              "plutonium": f"{MI}:plutonium_ingot", "uranium_235": f"{MI}:uranium_235_ingot",
              "uranium_238": f"{MI}:uranium_238_ingot", "oxidized_golem_steel": f"{ES}:oxidized_golem_steel_ingot",
              "unrealium": f"{ES}:unrealium_ingot", "shiny_meat": f"{PMW}:shiny_meat_ingot"})

GEMS.update({
    "starlit_diamond": ("Starlit Diamond", ES, 0xFFDED5F8, 3.0, None, ["lustrous", "refractive"], None, None),
    "sacred_crystal": ("Sacred Crystal", ELP, 0xFFCD7D28, 2.75, None, ["lustrous", "renew"],
                       [f"{ELP}:sacred_crystal"], None),
    "forger_gem": ("The Forger's Gem", ELP, 0xFF4F7670, 2.75, "hard", ["sturdy", "lustrous"],
                   [f"{ELP}:forger_gem"], None),
    "void_pearl": ("Pearl of the Void", ELP, 0xFF724C32, 4.0, None, ["cursed", "refractive"],
                   [f"{ELP}:void_pearl"], None),
    "star_of_lang": ("Star of Lang", INF, 0xFFA4A4A4, 2.5, None, ["lucky", "lustrous"], [f"{INF}:star_of_lang"],
                     None),
    "luminis_crystal": ("Luminis Crystal", BUD, 0xFFD07D55, 1.5, None, ["refractive", "lustrous"],
                        [f"{BUD}:luminis_crystal"], None),
    "void_zylex": ("Void Zylex", BUD, 0xFF2F2045, 2.5, None, ["cursed", "refractive"], [f"{BUD}:void_zylex"],
                   None),
    "golden_amber": ("Golden Amber", AET, 0xFFE7A447, 2.0, None, ["lustrous", "renew"],
                     [f"{AET}:golden_amber"], None),
    "bio_crystal": ("Bio Crystal", DAE, 0xFF9BACB3, 2.5, None, ["renew", "refractive"], [f"{DAE}:bio_crystal"],
                    None),
    "resonating_redstone_crystal": ("Resonating Redstone Crystal", EXU, 0xFF542F2C, 1.5, None,
                                    ["refractive", "brittle"], [f"{EXU}:resonating_redstone_crystal"], None),
})

MAIN_SETS.extend([
    ("annealed_copper", {"main": ["malleable", "soft", "sc:conductive"]}),
    ("blastproof_alloy", {"main": ["sturdy", "hard", "sc:bulwark", "sc:fireproof_core"]}),
    ("plutonium", {"main": ["heavy", "mighty", "sc:fission_core", "sc:radiation_shield"]}),
    ("uranium_235", {"main": ["heavy", "malleable", "sc:fission_core"]}),
    ("uranium_238", {"main": ["heavy", "sturdy", "sc:dense"]}),
    ("oxidized_golem_steel", {"main": ["sturdy", "heavy", "sc:ironclad", "sc:starlit"]}),
    ("unrealium", {"main": ["mighty", "refractive", "sc:starlit", "sc:quantum_shift"]}),
    ("starlight_ingot", {"main": ["light", "lustrous", "sc:starlit", "sc:endest_warp"]}),
    ("shiny_meat", {"main": ["soft", "lustrous", "sc:gilded"]}),
    ("starlit_diamond", {"main": ["lustrous", "refractive", "sc:starlit"], "setting": ["sc:starlit", "lucky"]}),
    ("sacred_crystal", {"main": ["lustrous", "renew", "sc:radiant"], "setting": ["renew", "lucky"]}),
    ("forger_gem", {"main": ["sturdy", "lustrous", "sc:ironclad"], "setting": ["sturdy", "lucky"]}),
    ("void_pearl", {"main": ["cursed", "refractive", "sc:endest_warp", "sc:soul_leech"],
                    "setting": ["sc:ender_pocket", "cursed"]}),
    ("star_of_lang", {"main": ["lucky", "lustrous", "sc:starlit"], "setting": ["lucky", "mighty"]}),
    ("luminis_crystal", {"main": ["refractive", "lustrous", "sc:luminous"], "setting": ["sc:luminous", "lucky"]}),
    ("void_zylex", {"main": ["cursed", "refractive", "sc:ender_pocket"], "setting": ["cursed", "lucky"]}),
    ("golden_amber", {"main": ["lustrous", "renew", "sc:gilded"], "setting": ["renew", "lucky"]}),
    ("bio_crystal", {"main": ["renew", "refractive", "sc:verdant"], "setting": ["renew", "lucky"]}),
    ("resonating_redstone_crystal", {"main": ["refractive", "brittle", "sc:pulse"], "setting": ["lucky", "lustrous"]}),
])

P.update({
    "afrit_essence": ("Afrit Essence", 0xFF803A3F, ["organic", "advanced"], [f"{OCC}:afrit_essence"], "L", {"coating": ["fiery", "sc:searing"]}),
    "marid_essence": ("Marid Essence", 0xFF438676, ["organic", "advanced"], [f"{OCC}:marid_essence"], "L", {"coating": ["aquatic", "sc:tidal"]}),
    "cruelty_essence": ("Cruelty Essence", 0xFF513D1B, ["organic", "intermediate"], [f"{OCC}:cruelty_essence"], "M", {"coating": ["mighty", "sc:frenzy"]}),
    "death_essence": ("Essence of Death", 0xFF2C2B22, ["organic", "intermediate"], [f"{EID}:death_essence"], "M", {"coating": ["cursed", "sc:grim_harvest"]}),
    "curseflame_powder": ("Curseflame Powder", 0xFF3FCB2A, ["organic", "intermediate"], [f"{MP}:curseflame_powder"], "M", {"coating": ["cursed", "sc:kindling"]}),
    "frostbite_essence": ("Frostbite Essence", 0xFFE7EDFF, ["organic", "intermediate"], [f"{PAS}:frostbite_essence"], "M", {"coating": ["sturdy", "sc:heat_sink"]}),
    "pastel_stardust": ("Stardust (Pastel)", 0xFF822D5B, ["organic", "intermediate"], [f"{PAS}:stardust"], "M", {"coating": ["lustrous", "sc:starlit"]}),
    "astral_stardust": ("Stardust (Astral Sorcery)", 0xFF102D80, ["organic", "intermediate"], [f"{AST}:stardust"], "M", {"coating": ["light", "sc:starlit"]}),
    "ichor_droplet": ("Ichor Droplet", 0xFFB5763C, ["organic", "advanced"], [f"{ELP}:ichor_droplet"], "M", {"coating": ["mighty", "sc:life_tithe"]}),
    "starlight_particle": ("Particle of Starlight", 0xFF7F8AA5, ["organic", "advanced"], [f"{ELP}:starlight_particle"], "L", {"coating": ["light", "sc:endest_warp"]}),
    "starfire": ("Starfire", 0xFFE26C4F, ["organic", "advanced"], [f"{ES}:starfire"], "M", {"coating": ["fiery", "sc:radiant"]}),
    "soul_dew": ("Soul Dew", 0xFF7986BD, ["organic", "advanced"], [f"{ES}:soul_dew"], "L", {"coating": ["renew", "sc:soulbound"]}),
    "ice_dragon_blood": ("Ice Dragon Blood", 0xFF61B4B3, ["organic", "advanced"], [f"{IAF}:ice_dragon_blood"], "L", {"coating": ["sturdy", "sc:frostproof"]}),
    "glowslime": ("Glowslime", 0xFF8BCEC2, ["organic", "basic"], [f"{HYA}:glowslime"], "E", {"coating": ["flexible", "sc:luminous"]}),
    "banana_slug_slime": ("Banana Slug Slime", 0xFFEAD195, ["organic", "basic"], [f"{AM}:banana_slug_slime"], "E", {"coating": ["flexible", "renew"]}),
    "pink_slime_ball": ("Pink Slime Ball", 0xFFC789C7, ["organic", "basic"], [f"{IFO}:pink_slime"], "M", {"coating": ["flexible", "malleable"]}),
    "venomgland_sac": ("Venomgland Sac", 0xFF95AD2D, ["organic", "intermediate"], [f"{NEV}:venomgland_sac"], "M", {"coating": ["venom", "sc:venomous"]}),
    "coniceras_shell": ("Coniceras Shell", 0xFF796E88, ["organic", "intermediate"], [f"{ES}:coniceras_shell"], "M", {"coating": ["sturdy", "hard"]}),
    "shadow_snail_shell": ("Shadow Snail Shell", 0xFF3E4E68, ["organic", "intermediate"], [f"{ES}:shadow_snail_shell"], "M", {"coating": ["sturdy", "sc:shade"]}),
    "tidal_claws": ("Tidal Claws", 0xFF3E6E7A, ["organic", "advanced"], [f"{CAT}:tidal_claws"], "L", {"tip": ["aquatic", "sc:death_roll"]}),
    "cockroach_wing_fragment": ("Cockroach Wing Fragment", 0xFF51382D, ["organic", "basic"], [f"{AM}:cockroach_wing_fragment"], "E", {"fletching": ["sc:keen_flight"]}),
    "creteor_hide": ("Creteor Hide", 0xFFA55CB5, ["organic", "intermediate"], [f"{ES}:creteor_hide"], "M", {"binding": ["flexible", "sturdy"], "grip": ["flexible", "sturdy"]}),
    "milky_resin": ("Milky Resin", 0xFFD78D74, ["organic", "basic"], [f"{PAS}:milky_resin"], "E", {"binding": ["flexible", "renew"]}),
    "tenacious_vine": ("Tenacious Vine", 0xFF3A3661, ["fiber", "advanced"], [f"{ES}:tenacious_vine"], "L", {"cord": [], "binding": ["flexible", "renew"]}),
    "skyroot_stick": ("Skyroot Stick", 0xFF3B3A2B, ["wood", "basic"], [f"{AET}:skyroot_stick"], "E", {"rod": ["light", "flexible"]}),
    "dragonbone_chunk": ("Dragonbone Chunk", 0xFF9D919A, ["organic", "intermediate"], [f"{PAS}:dragonbone_chunk"], "M", {"rod": ["sturdy", "hard"]}),
    "rune_air": ("Rune of Air", 0xFFB4BBB6, ["gem", "intermediate"], ["botania:rune_air"], "M", {"setting": ["light", "sc:swiftness"]}),
    "rune_water": ("Rune of Water", 0xFFAFB0AD, ["gem", "intermediate"], ["botania:rune_water"], "M", {"setting": ["aquatic", "sc:tidal"]}),
    "rune_earth": ("Rune of Earth", 0xFFB5B5A0, ["gem", "intermediate"], ["botania:rune_earth"], "M", {"setting": ["sturdy", "sc:rooted"]}),
    "rune_fire": ("Rune of Fire", 0xFFBDB39E, ["gem", "intermediate"], ["botania:rune_fire"], "M", {"setting": ["fiery", "sc:kindling", "mighty"]}),
    "rune_mana": ("Rune of Mana", 0xFFC1B2B0, ["gem", "intermediate"], ["botania:rune_mana"], "M", {"setting": ["lucky", "sc:experience_mend"]}),
    "rune_spring": ("Rune of Spring", 0xFFC8BAAB, ["gem", "intermediate"], ["botania:rune_spring"], "L", {"setting": ["renew", "sc:verdant", "lucky"]}),
    "rune_summer": ("Rune of Summer", 0xFFA9BFB2, ["gem", "intermediate"], ["botania:rune_summer"], "L", {"setting": ["fiery", "sc:radiant"]}),
    "rune_autumn": ("Rune of Autumn", 0xFFC5BD99, ["gem", "intermediate"], ["botania:rune_autumn"], "L", {"setting": ["lucky", "sc:grim_harvest"]}),
    "rune_winter": ("Rune of Winter", 0xFFC8C5B5, ["gem", "intermediate"], ["botania:rune_winter"], "L", {"setting": ["sturdy", "sc:heat_sink", "lucky"]}),
    "rune_lust": ("Rune of Lust", 0xFFC2B3AB, ["gem", "intermediate"], ["botania:rune_lust"], "L", {"setting": ["lucky", "sc:life_tithe"]}),
    "rune_gluttony": ("Rune of Gluttony", 0xFFB8B5A5, ["gem", "intermediate"], ["botania:rune_gluttony"], "L", {"setting": ["mighty", "sc:soul_leech"]}),
    "rune_greed": ("Rune of Greed", 0xFFB6B3A1, ["gem", "intermediate"], ["botania:rune_greed"], "L", {"setting": ["lucky", "sc:gilded"]}),
    "rune_sloth": ("Rune of Sloth", 0xFFBCB8A5, ["gem", "intermediate"], ["botania:rune_sloth"], "L", {"setting": ["sturdy", "sc:dense", "lucky"]}),
    "rune_wrath": ("Rune of Wrath", 0xFFB2AD9D, ["gem", "intermediate"], ["botania:rune_wrath"], "L", {"setting": ["mighty", "sc:frenzy"]}),
    "rune_envy": ("Rune of Envy", 0xFFBAB3A8, ["gem", "intermediate"], ["botania:rune_envy"], "L", {"setting": ["cursed", "sc:mimic"]}),
    "rune_pride": ("Rune of Pride", 0xFFB7B4A2, ["gem", "intermediate"], ["botania:rune_pride"], "L", {"setting": ["mighty", "sc:overdrive"]}),
    "animation_core": ("Animation Core", 0xFF6B6B6B, ["gem", "intermediate"], ["goety:animation_core"], "M", {"setting": ["lucky", "sc:clockwork"]}),
    "wind_core": ("Wind Core", 0xFFC09F49, ["gem", "intermediate"], ["goety:wind_core"], "M", {"setting": ["light", "sc:swiftness"]}),
    "hunger_core": ("Hunger Core", 0xFF233C40, ["gem", "intermediate"], ["goety:hunger_core"], "M", {"setting": ["mighty", "sc:soul_leech"]}),
    "mystic_core": ("Mystic Core", 0xFF9C4BB6, ["gem", "intermediate"], ["goety:mystic_core"], "M", {"setting": ["lucky", "sc:luminous"]}),
    "void_echo": ("Echo of the Void", 0xFF691A8F, ["gem", "intermediate"], ["goety:void_echo"], "M", {"setting": ["cursed", "sc:endest_warp"]}),
    "earth_heart": ("Heart of the Earth", 0xFF526F6E, ["gem", "intermediate"], ["enigmaticlegacyplus:earth_heart"], "M", {"setting": ["sturdy", "sc:rooted"]}),
    "eye_of_nebula": ("Eye of the Nebula", 0xFF2C404F, ["gem", "intermediate"], ["enigmaticlegacyplus:eye_of_nebula"], "M", {"setting": ["sc:ender_pocket", "lucky"]}),
    "blazing_core": ("Blazing Core", 0xFF543F35, ["gem", "intermediate"], ["enigmaticlegacyplus:blazing_core"], "M", {"setting": ["fiery", "sc:searing"]}),
    "ocean_stone": ("Will of the Ocean", 0xFF4D4F63, ["gem", "intermediate"], ["enigmaticlegacyplus:ocean_stone"], "M", {"setting": ["aquatic", "sc:tidal"]}),
    "magic_stone": ("Magic Stone", 0xFF853268, ["gem", "intermediate"], ["eternal_starlight:magic_stone"], "M", {"setting": ["lucky", "sc:starlit"]}),
    "seeking_eye": ("Seeking Eye", 0xFF6E538B, ["gem", "intermediate"], ["eternal_starlight:seeking_eye"], "M", {"setting": ["sc:farsight", "lucky"]}),
    "nightfall_spider_eye": ("Nightfall Spider Eye", 0xFF5A5E96, ["gem", "intermediate"], ["eternal_starlight:nightfall_spider_eye"], "M", {"setting": ["lucky", "sc:venomous"]}),
    "ancient_motive_core": ("Ancient Motive Core", 0xFF6B422E, ["gem", "intermediate"], ["embers:ancient_motive_core"], "M", {"setting": ["mighty", "sc:power_core"]}),
    "eldritch_eye": ("Eldritch Eye", 0xFF8A6728, ["gem", "intermediate"], ["thaumaturge:eldritch_eye"], "M", {"setting": ["cursed", "sc:farsight"]}),
    "redstone_core": ("Redstone Core", 0xFF805942, ["gem", "intermediate"], ["dungeonnowloading:redstone_core"], "M", {"setting": ["lucky", "sc:pulse"]}),
    "mendstone": ("Mendstone", 0xFF659294, ["gem", "intermediate"], ["dungeonnowloading:mendstone"], "M", {"setting": ["renew", "sc:experience_mend", "lucky"]}),
    "moonstone_core": ("Moonstone Core", 0xFF6B97C0, ["gem", "intermediate"], ["pastel:moonstone_core"], "M", {"setting": ["sc:lunar", "lucky"]}),
    "sun_emblem": ("Sun Emblem", 0xFF937D42, ["gem", "intermediate"], ["tide:sun_emblem"], "M", {"setting": ["sc:radiant", "lucky"]}),
    "obsidian_fragment": ("Obsidian Fragment", 0xFF181127, ["gem", "intermediate"], ["tide:obsidian_fragment"], "M", {"setting": ["sturdy", "fireproof", "mighty"]}),
})

DIFF_METALS.update({
    "annealed_copper": ("machine", 1.5, 1, 0.0, "copper annealed in Modern Industrialization's blast furnace"),
    "blastproof_alloy": ("machine", 3.75, 2, 0.0, "stainless steel and tungsten fused with plasma (Modern Industrialization)"),
    "plutonium": ("machine", 3.75, 2, 0.0, "bred in a nuclear reactor from uranium-238 (Modern Industrialization)"),
    "uranium_235": ("machine", 2.75, 2, 0.0, "uranium enriched in centrifuges (Modern Industrialization)"),
    "uranium_238": ("machine", 2.25, 2, 0.0, "uranium split in centrifuges (Modern Industrialization)"),
    "oxidized_golem_steel": ("boss", ("starlight", 2, "Starlight Golem"), 1, 0.0,
                             "the Starlight Golem and golem forge chests (Eternal Starlight)"),
    "unrealium": ("crafted", 3.75, 2, 0.0, "deepsilver, golem steel, magic stone and soul dew alloyed"),
    "starlight_ingot": ("crafted", 3.75, 2, 0.0, "etherium and Particles of Starlight from End chests"),
    "shiny_meat": ("crafted", 1.25, 2, 0.0, "a meat ingot cast in molten gold (Productive Metalworks)"),
})
DIFF_GEMS.update({
    "starlit_diamond": ("ore", ("starlight", "rare"), 1, 0.0, "Eternal Starlight's starlit diamond ore"),
    "sacred_crystal": ("mob", "nether", 1, 0.25, "Enigmatic Legacy's ichor sprites"),
    "forger_gem": ("crafted", 2.5, 1, 0.0, "a diamond, iron and netherite scrap in a quartz ring; also in chests"),
    "void_pearl": ("chest", "end", 1, 0.5, "rare End chests, or the spellstone table"),
    "star_of_lang": ("mob", "overworld", 1, 0.5, "Infinity's bishops"),
    "luminis_crystal": ("ore", ("overworld", "uncommon"), 1, 0.0, "luminis ore (Buddycards)"),
    "void_zylex": ("crafted", 2.5, 1, 0.0, "bartered from Buddycards' zylex traders"),
    "golden_amber": ("crafted", 2.0, 1, 0.0, "stripped from golden oak in the Aether; also in its dungeons"),
    "bio_crystal": ("mob", "aether", 1, 0.25, "Deep Aether's venomite bubbles"),
    "resonating_redstone_crystal": ("crafted", 1.5, 1, 0.0, "redstone and an ender shard (Excessive Utilities)"),
})
_R = "a runic altar: manasteel, mana powder and"
DIFF_PARTS.update({
    "afrit_essence": ("crafted", 3.0, 2, 0.25, "an afrit summoned and killed in an Occultism ritual (iesnium, netherrack)"),
    "marid_essence": ("crafted", 3.0, 2, 0.25, "a marid summoned and killed in an Occultism ritual (a conduit, a trident)"),
    "cruelty_essence": ("crafted", 2.25, 2, 0.0, "a goat possessed in an Occultism ritual, then killed"),
    "death_essence": ("crafted", 1.75, 1, 0.0, "a zombie heart, bones and rotten flesh in Eidolon's crucible"),
    "curseflame_powder": ("mob", "overworld", 1, 0.25, "Monster Plus' wisps"),
    "frostbite_essence": ("chest", "overworld", 1, 0.5, "Pastel's city below and manor chests, or crushed ice"),
    "pastel_stardust": ("crafted", 2.0, 1, 0.0, "shooting stars (Pastel)"),
    "astral_stardust": ("crafted", 2.0, 1, 0.0, "celestial crystal clusters (Astral Sorcery)"),
    "ichor_droplet": ("mob", "nether", 1, 0.25, "ichor sprites, wandering piglins and ghasts (Enigmatic Legacy)"),
    "starlight_particle": ("chest", "end", 1, 0.25, "End chests (Enigmatic Legacy)"),
    "starfire": ("mob", "starlight", 1, 0.25, "a gift from Eternal Starlight's starfire birds"),
    "soul_dew": ("boss", ("starlight", 2, "Lunar Monstrosity"), 1, 0.0, "the Lunar Monstrosity and tangled"),
    "ice_dragon_blood": ("crafted", 3.0, 2, 0.0, "ice dragon scales in a dragonforge; mausoleum chests"),
    "glowslime": ("mob", "overworld", 1, 0.0, "Hybrid Aquatic's barreleyes and crown jellyfish"),
    "banana_slug_slime": ("mob", "overworld", 1, 0.0, "Alex's Mobs' banana slugs"),
    "pink_slime_ball": ("machine", 2.0, 1, 0.0, "Industrial Foregoing's mob slaughter factory"),
    "venomgland_sac": ("mob", "overworld", 1, 0.5, "Neovitae's daemonium pestis"),
    "coniceras_shell": ("mob", "starlight", 1, 0.0, "Eternal Starlight's coniceras"),
    "shadow_snail_shell": ("mob", "starlight", 1, 0.0, "Eternal Starlight's shadow snails"),
    "tidal_claws": ("boss", ("overworld", 3, "The Leviathan"), 1, 0.0, "the Leviathan (L_Ender's Cataclysm)"),
    "cockroach_wing_fragment": ("mob", "overworld", 1, 0.0, "Alex's Mobs' cockroaches"),
    "creteor_hide": ("mob", "starlight", 1, 0.0, "Eternal Starlight's creteors"),
    "milky_resin": ("crafted", 1.25, 1, 0.0, "weeping gala fronds (Pastel)"),
    "tenacious_vine": ("boss", ("starlight", 2, "Lunar Monstrosity"), 1, 0.0, "the Lunar Monstrosity (Eternal Starlight)"),
    "skyroot_stick": ("crafted", 1.0, 1, 0.0, "skyroot planks (the Aether)"),
    "dragonbone_chunk": ("crafted", 2.0, 1, 0.0, "cracked dragonbone and kindlings (Pastel)"),
    **{r: ("crafted", 1.75, 1, 0.0, f"{_R} {what}") for r, what in (
        ("rune_air", "feathers and string"), ("rune_water", "a fishing rod and sugar cane"),
        ("rune_earth", "stone and mushrooms"), ("rune_fire", "coal, gunpowder and nether brick"))},
    "rune_mana": ("crafted", 2.0, 1, 0.0, f"{_R} mana pearls"),
    **{r: ("crafted", 2.0, 2, 0.0, "two elemental runes on a runic altar") for r in (
        "rune_spring", "rune_summer", "rune_autumn", "rune_winter")},
    **{r: ("crafted", 2.5, 2, 0.0, "a season rune, an elemental rune, mana diamonds and mana quartz") for r in (
        "rune_lust", "rune_gluttony", "rune_greed", "rune_sloth", "rune_wrath", "rune_envy", "rune_pride")},
    "animation_core": ("crafted", 2.0, 2, 0.0, "a Goety ritual (an empty focus) or sorcerers"),
    "wind_core": ("crafted", 2.0, 2, 0.0, "a Goety ritual with a wind charge, or sorcerers"),
    "hunger_core": ("crafted", 2.25, 2, 0.0, "a Goety ritual with savage teeth, or sorcerers"),
    "mystic_core": ("crafted", 2.0, 2, 0.0, "a Goety ritual with amethyst and ender pearls, or sorcerers and vaults"),
    "void_echo": ("mob", "end", 1, 0.25, "Goety's ender keepers"),
    "earth_heart": ("chest", "overworld", 1, 0.0, "Overworld chests and spellstone huts (Enigmatic Legacy)"),
    "eye_of_nebula": ("chest", "end", 1, 0.25, "End chests, or the spellstone table"),
    "blazing_core": ("chest", "nether", 1, 0.25, "Nether chests, or the spellstone table"),
    "ocean_stone": ("crafted", 2.5, 1, 0.0, "a heart of the sea on the spellstone table; ocean chests"),
    "magic_stone": ("mob", "starlight", 1, 0.0, "Eternal Starlight's ectostones"),
    "seeking_eye": ("mob", "starlight", 1, 0.0, "Eternal Starlight's seekers and the Gatekeeper"),
    "nightfall_spider_eye": ("mob", "starlight", 1, 0.0, "Eternal Starlight's nightfall spiders"),
    "ancient_motive_core": ("mob", "overworld", 1, 0.5, "Embers' ancient golems, or its alchemy"),
    "eldritch_eye": ("crafted", 3.0, 2, 0.0, "an ender eye and a void seed infused (Thaumaturge); eldritch guardians"),
    "redstone_core": ("chest", "overworld", 1, 0.25, "Dungeon Now Loading's temple of duality"),
    "mendstone": ("crafted", 2.5, 2, 0.0, "durite and lapis; the Chaos Spawner"),
    "moonstone_core": ("chest", "overworld", 1, 0.5, "Pastel's seed vaults and preservation turrets"),
    "sun_emblem": ("crafted", 1.5, 1, 0.0, "fished (Tide)"),
    "obsidian_fragment": ("crafted", 1.75, 1, 0.0, "lava fishing crates (Tide)"),
})
DIFF_FROM.update({
    "unrealium": ["deepsilver", "golem_steel", "magic_stone", "soul_dew"], "starlight_ingot": ["etherium"],
    "plutonium": ["uranium_238"], "rune_spring": ["rune_fire", "rune_water"], "rune_summer": ["rune_air", "rune_earth"],
    "rune_autumn": ["rune_air", "rune_fire"], "rune_winter": ["rune_earth", "rune_water"],
    "rune_lust": ["rune_air", "rune_summer"], "rune_gluttony": ["rune_fire", "rune_winter"],
    "rune_greed": ["rune_spring", "rune_water"], "rune_sloth": ["rune_air", "rune_autumn"],
    "rune_wrath": ["rune_earth", "rune_winter"], "rune_envy": ["rune_water", "rune_winter"],
    "rune_pride": ["rune_fire", "rune_summer"], "mendstone": ["durite"], "hunger_core": ["savage_tooth"],
    "ice_dragon_blood": ["ice_dragonscale"],
})
DIFF_MOD_ORDER.update({
    "modern_industrialization_nuclear": [["uranium_238"], ["uranium_235"], ["plutonium"]],
    "botania_runes": [["rune_air", "rune_water", "rune_earth", "rune_fire"], ["rune_mana", "rune_spring", "rune_summer",
                      "rune_autumn", "rune_winter"], ["rune_lust", "rune_gluttony", "rune_greed", "rune_sloth",
                      "rune_wrath", "rune_envy", "rune_pride"]],
})
SET_THEME.update({
    "annealed_copper": "energy", "blastproof_alloy": "bulwark", "plutonium": "energy", "uranium_235": "energy",
    "uranium_238": "energy", "oxidized_golem_steel": "bulwark", "unrealium": "star", "starlight_ingot": "star",
    "shiny_meat": "fortune", "starlit_diamond": "star", "sacred_crystal": "star", "forger_gem": "bulwark",
    "void_pearl": "void", "star_of_lang": "star", "luminis_crystal": "star", "void_zylex": "void",
    "golden_amber": "fortune", "bio_crystal": "verdant", "resonating_redstone_crystal": "energy",
})
MOD_NAMES.setdefault(INF, "Infinity")
MOD_NAMES.setdefault(PMW, "Productive Metalworks")
SECTIONS["Tech mods"].add(PMW)
SECTIONS["Adventure and boss mods"].add(INF)
