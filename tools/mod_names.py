"""Display names of the mods Silent Crossroads has materials for, and how the docs and the guide group them."""

MOD_NAMES = {
    "ars_nouveau": "Ars Nouveau", "malum": "Malum", "forbidden_arcanus": "Forbidden Arcanus", "thaumaturge": "Thaumaturge",
    "thaumadditions": "Thaumic Additions", "voidinspire": "Void Inspire", "thaumaturgetechcompats": "Thaumaturge Tech Compats",
    "thaumaturge_tinkerer": "Thaumaturge Tinkerer", "thaumaturgictinkerer": "Thaumaturgic Tinkerer", "thaumaturgetinker": "Thaumaturge Tinkers", "dragonsofberk": "Dragons of Berk", "farmersdelight": "Farmer's Delight", "minersdelight": "Miner's Delight", "mynethersdelight": "My Nether's Delight", "twilightdelight": "Twilight Delight", "spawn": "Spawn", "thaumaturgicwonders": "Thaumic Wonders", "thaumictwilight": "Thaumic Twilight",
    "occultism": "Occultism", "eidolon_repraised": "Eidolon", "astralsorcery": "Astral Sorcery", "hexerei": "Hexerei",
    "evilcraft": "EvilCraft", "pastel": "Pastel", "enderio": "Ender IO", "powah": "Powah",
    "draconicevolution": "Draconic Evolution", "draconicadditions": "Draconic Additions",
    "immersiveengineering": "Immersive Engineering", "immersive_mechanical": "Immersive Mechanical", "create": "Create",
    "ae2": "Applied Energistics 2", "refinedstorage": "Refined Storage", "projecte": "ProjectE",
    "projectexpansion": "ProjectExpansion", "actuallyadditions": "Actually Additions",
    "excessive_utilities": "Excessive Utilities", "timevortex": "Time Vortex", "justdirethings": "Just Dire Things",
    "mysticalagriculture": "Mystical Agriculture", "mysticalagradditions": "Mystical Agradditions", "mekanism": "Mekanism",
    "iceandfire": "Ice and Fire", "cataclysm": "L_Ender's Cataclysm", "twilightforest": "Twilight Forest",
    "mowziesmobs": "Mowzie's Mobs", "bookofdragons": "Book of Dragons", "randomium": "Randomium",
    "fluxnetworks": "Flux Networks", "avaritia": "Avaritia",
    "supplementaries": "Supplementaries", "solarflux": "Solar Flux Reborn", "wyrmroost": "Wyrmroost", "antarchy": "Antarchy", "knightquest": "Knight Quest",
    "allthemodium": "Allthemodium", "alltheores": "All the Ores", "gobber2": "Gobber", "alexsmobs": "Alex's Mobs",
    "quark": "Quark", "crittersandcompanions": "Critters and Companions", "companions": "Companions",
    "upgrade_aquatic": "Upgrade Aquatic", "hybrid_aquatic": "Hybrid Aquatic", "starcatcher": "Starcatcher",
    "tide": "Tide", "buddycards": "Buddycards", "aether": "The Aether", "undergarden": "The Undergarden",
    "botania": "Botania", "embers": "Embers", "irons_spellbooks": "Iron's Spells", "apotheosis": "Apotheosis",
    "deeperdarker": "Deeper and Darker", "the_bumblezone": "The Bumblezone", "oritech": "Oritech",
    "industrialforegoing": "Industrial Foregoing", "born_in_chaos_v1": "Born in Chaos", "aquaculture": "Aquaculture 2",
    "magistuarmory": "Epic Knights", "vanillabackport": "Vanilla Backport", "apothic_enchanting": "Apothic Enchanting", "minecraft": "Vanilla", "c": "Several mods", "silentcrossroads": "Several mods",
}

SECTIONS = {
    "Crossroads alloys": set(),
    "Magic mods": {"ars_nouveau", "malum", "forbidden_arcanus", "thaumaturge", "thaumadditions", "voidinspire",
                   "thaumaturgetechcompats", "thaumaturge_tinkerer", "thaumaturgictinkerer", "thaumaturgetinker", "thaumaturgicwonders", "thaumictwilight", "occultism",
                   "eidolon_repraised", "astralsorcery", "hexerei", "evilcraft", "pastel", "botania", "irons_spellbooks",
                   "apotheosis", "apothic_enchanting"},
    "Tech mods": {"enderio", "powah", "draconicevolution", "draconicadditions", "immersiveengineering",
                  "immersive_mechanical", "create", "ae2", "refinedstorage", "projecte", "projectexpansion",
                  "actuallyadditions", "excessive_utilities", "timevortex", "justdirethings", "mysticalagriculture",
                  "embers", "oritech", "industrialforegoing", "fluxnetworks", "solarflux",
                  "mysticalagradditions", "mekanism", "avaritia"},
    "Adventure and boss mods": {"iceandfire", "cataclysm", "twilightforest", "mowziesmobs", "wyrmroost", "antarchy",
                                "knightquest", "aether", "undergarden", "deeperdarker", "the_bumblezone",
                                "bookofdragons", "dragonsofberk", "born_in_chaos_v1", "magistuarmory"},
    "Ore mods": {"allthemodium", "alltheores", "gobber2", "randomium"},
    "Creatures, nature and vanilla": {"alexsmobs", "quark", "crittersandcompanions", "companions", "upgrade_aquatic",
                                      "hybrid_aquatic", "starcatcher", "tide", "supplementaries", "aquaculture", "vanillabackport", "buddycards", "spawn",
                                      "farmersdelight", "minersdelight", "mynethersdelight", "twilightdelight",
                                      "minecraft", "c", "silentcrossroads"},
}

# 0.38: the eighteen new mods (tools/compat_038.py)
import compat_038 as _c38  # noqa: E402

MOD_NAMES.update(_c38.MOD_NAMES)
for _section, _mods in _c38.SECTIONS.items():
    SECTIONS[_section] |= _mods

# 0.39: the twenty new mods (tools/compat_039.py)
import compat_039 as _c39  # noqa: E402

MOD_NAMES.update(_c39.MOD_NAMES)
for _section, _mods in _c39.SECTIONS.items():
    SECTIONS[_section] |= _mods
