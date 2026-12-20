"""Crossroads alloys: new metals made from two to four mods' materials, carrying their parents' signature traits.

An alloy only exists when all of its mods are installed: its ingot item is registered only then (the list is
written to assets/silentcrossroads/alloys.json for the Java side), and its recipe has mod_loaded conditions.

Balance (alloys.py): an alloy sits at its strongest parent's harvest tier and stage. Each stat starts as the best of
its parents' plus a bonus for the work of making it (5% from two metals, 8% from three, 10% from four), capped at 5%
over the top of the strongest parent's tier band (iron, diamond, netherite) and just under the top Allthemodium alloy.
After the metals are balanced, alloys.py --restat scores the alloy (metal_difficulty.alloy_difficulty) and raises any
stat its difficulty asks for, never below that starting value. It costs two ingots of each parent plus a catalyst for as many alloy ingots as it
has parents (two metal ingots per alloy ingot), in the crafting grid or the Gear Forge.
"""


# Alloy metals that are another mod's Silent Gear material, not one of ours: a copy of that material's file for the
# generator to read its stats, name and ingredient (it isn't shipped: the game uses the other mod's own material).
EXTERNAL = {
    "steel": "external/silentgear_steel.json",   # Silent Gear's Steel (c:ingots/steel: Epic Knights' steel, and others')
    # Silent Gear's own common metals, for alloys with the most used tech mods (0.37)
    "brass": "external/silentgear_brass.json",                  # Create
    "osmium": "external/silentgear_osmium.json",                # Mekanism
    "electrum": "external/silentgear_electrum.json",            # Immersive Engineering and others
    "refined_obsidian": "external/silentgear_refined_obsidian.json",    # Mekanism
    "refined_glowstone": "external/silentgear_refined_glowstone.json",  # Mekanism
}


def material_file(mid, root):
    """The material file for an alloy metal: ours, or the copy of another mod's (EXTERNAL)."""
    import os
    if mid in EXTERNAL:
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), EXTERNAL[mid])
    return os.path.join(root, "data", "silentcrossroads", "silentgear_materials", f"{mid}.json")


class Alloy:
    def __init__(self, id, name, parents, mods, catalyst, colors):
        assert 2 <= len(parents) <= 4 and len(mods) == len(parents) and len(colors) == len(parents), id
        self.id = id
        self.name = name
        self.parents = parents
        self.mods = tuple(dict.fromkeys(mods))  # each mod once
        self.catalyst = catalyst
        self.colors = colors  # one hex color per parent; the ingot's color flows through the parents in this order


ALLOYS = [
    Alloy("spirit_steel", "Spirit Steel", ("soul_stained_steel", "dark_steel"), ("malum", "enderio"),
          "minecraft:soul_sand", ("4E525E", "A070E0")),
    Alloy("arcane_conduit", "Arcane Conduit", ("thaumium", "energized_steel"), ("thaumaturge", "powah"),
          "minecraft:redstone", ("5E4A8C", "E0B23A")),
    Alloy("starlit_fluix", "Starlit Fluix", ("starmetal", "fluix"), ("astralsorcery", "ae2"),
          "minecraft:glowstone_dust", ("2B3F8C", "8A4FD8")),
    Alloy("sanctified_gold", "Sanctified Gold", ("hallowed_gold", "deorum"), ("malum", "forbidden_arcanus"),
          "minecraft:amethyst_shard", ("F2D27A", "E8A93C")),
    Alloy("frostforged_steel", "Frostforged Steel", ("dragonsteel_ice", "knightly_ingot"),
          ("iceandfire", "twilightforest"), "minecraft:blue_ice", ("9FD8F0", "6E7F5A")),
    Alloy("voidcursed_metal", "Voidcursed Metal", ("cursium", "void_metal"), ("cataclysm", "thaumaturge"),
          "minecraft:ender_eye", ("2A1F33", "6B2E6E")),
    Alloy("draconic_matter", "Draconic Matter", ("draconium", "dark_matter"), ("draconicevolution", "projecte"),
          "minecraft:dragon_breath", ("1C1826", "8A40E0")),
    Alloy("awakened_red_matter", "Awakened Red Matter", ("awakened_draconium", "red_matter"),
          ("draconicevolution", "projecte"), "minecraft:nether_star", ("E0702A", "A3121A")),
    Alloy("hellforged_steel", "Hellforged Steel", ("fiery_ingot", "ignitium"), ("twilightforest", "cataclysm"),
          "minecraft:blaze_powder", ("E04A1A", "3A1A14")),
    Alloy("stormcharged_steel", "Stormcharged Steel", ("dragonsteel_lightning", "energized_steel"),
          ("iceandfire", "powah"), "minecraft:lightning_rod", ("8A5AE0", "E0C84A")),
    Alloy("eclipsed_starmetal", "Eclipsed Starmetal", ("eclipse_alloy", "starmetal"),
          ("justdirethings", "astralsorcery"), "minecraft:phantom_membrane", ("2A2050", "6A8AE0")),
    Alloy("abyssal_bedrockium", "Abyssal Bedrockium", ("bedrockium", "ancient_metal"),
          ("excessive_utilities", "cataclysm"), "minecraft:crying_obsidian", ("2A2A30", "C9A66B")),
    Alloy("elvenguard_steel", "Elvenguard Steel", ("terrasteel", "knightly_ingot"), ("botania", "twilightforest"),
          "minecraft:emerald", ("4CB84C", "C9D6A3")),
    Alloy("skyborne_mithril", "Skyborne Mithril", ("gravitite", "mithril"), ("aether", "irons_spellbooks"),
          "minecraft:feather", ("D05AC8", "A9C7E0")),
    Alloy("sunforged_pyrium", "Sunforged Pyrium", ("dawnstone", "pyrium"), ("embers", "irons_spellbooks"),
          "minecraft:magma_cream", ("E8B04A", "D84A1A")),
    Alloy("manaforged_draconium", "Manaforged Draconium", ("manasteel", "draconium"),
          ("botania", "draconicevolution"), "minecraft:ender_pearl", ("4A8CE0", "7A4ABF")),
    Alloy("overcharged_allthemodium", "Overcharged Allthemodium", ("allthemodium", "fluxite"),
          ("allthemodium", "oritech"), "minecraft:echo_shard", ("E8A83A", "3FD8C8")),
    # three and four metals
    Alloy("ironclad_composite", "Ironclad Composite", ("wrought_iron", "ferricore", "quartz_enriched_iron"),
          ("twilightforest", "justdirethings", "refinedstorage"), "minecraft:copper_ingot",
          ("8A8A92", "B86A3A", "D8D8E8")),
    Alloy("wraithbound_iesnium", "Wraithbound Iesnium", ("iesnium", "malignant_pewter", "soularium"),
          ("occultism", "malum", "enderio"), "minecraft:soul_soil", ("5AE0C8", "6A4A8A", "7A5A3A")),
    Alloy("dreamstar_zeiton", "Dreamstar Zeiton", ("starmetal", "dream_metal", "zeiton"),
          ("astralsorcery", "voidinspire", "timevortex"), "minecraft:amethyst_shard", ("2B3F8C", "C88AE8", "3AC8D8")),
    Alloy("resonant_conductium", "Resonant Conductium", ("energized_steel", "vibrant_alloy", "fluxite", "fluix"),
          ("powah", "enderio", "oritech", "ae2"), "minecraft:redstone_block", ("E0C84A", "8AE04A", "3FD8C8", "8A4FD8")),
    Alloy("endbound_alloy", "Endbound Alloy", ("gobber_end", "end_steel", "enderite"),
          ("gobber2", "enderio", "cataclysm"), "minecraft:popped_chorus_fruit", ("B04AE0", "E8E0B0", "3A2A5A")),
    Alloy("sovereign_alloy", "Sovereign Alloy", ("insanium", "vibranium", "awakened_draconium"),
          ("mysticalagradditions", "allthemodium", "draconicevolution"), "minecraft:nether_star",
          ("8A2AC8", "3AD86A", "F07A1E")),
    Alloy("bloomsteel", "Bloomsteel", ("manasteel", "prudentium", "steeleaf_ingot"),
          ("botania", "mysticalagriculture", "twilightforest"), "minecraft:flowering_azalea",
          ("4A8CE0", "E0A82A", "6AB83A")),
    Alloy("aurelian_thaumium", "Aurelian Thaumium", ("thaumium", "mithrillium", "deorum"),
          ("thaumaturge", "thaumadditions", "forbidden_arcanus"), "minecraft:lapis_lazuli",
          ("5E4A8C", "A9D0E0", "E8A93C")),
    Alloy("cinderforged_steel", "Cinderforged Steel", ("dark_steel", "blazegold", "nichrome"),
          ("enderio", "justdirethings", "immersive_mechanical"), "minecraft:magma_block",
          ("3A3A40", "F0A030", "B0A8A0")),
    Alloy("phantom_voidmetal", "Phantom Voidmetal", ("charged_void_metal", "void_metal", "ghost_ingot"),
          ("voidinspire", "thaumaturge", "iceandfire"), "minecraft:phantom_membrane",
          ("6A4AC8", "2A1F33", "C8E8F0")),
    # from the most widely used mods, so most packs can make them: two early, two mid game, two endgame
    Alloy("quartzsteel", "Quartzsteel", ("andesite_alloy", "certus_quartz"), ("create", "ae2"),
          "minecraft:quartz", ("A8A89A", "B8D8F0")),
    Alloy("skyborn_manasteel", "Skyborn Manasteel", ("manasteel", "zanite"), ("botania", "aether"),
          "minecraft:feather", ("4A8CE0", "8A5AE0")),
    Alloy("elven_fluix", "Elven Fluix", ("elementium", "fluix"), ("botania", "ae2"), "minecraft:amethyst_shard",
          ("F08AC8", "8A4FD8")),
    Alloy("knightly_mithril", "Knightly Mithril", ("knightly_ingot", "mithril"), ("twilightforest", "irons_spellbooks"),
          "minecraft:diamond", ("C9D6A3", "A9C7E0")),
    Alloy("supreme_allthemodium", "Supreme Allthemodium", ("allthemodium", "supremium"),
          ("allthemodium", "mysticalagriculture"), "minecraft:nether_star", ("E8A83A", "E02A2A")),
    Alloy("draconic_vibranium", "Draconic Vibranium", ("vibranium", "awakened_draconium"),
          ("allthemodium", "draconicevolution"), "minecraft:dragon_breath", ("3AD86A", "F07A1E")),
    # 0.27: thirty more, from new pairs of metals and mods (ten early, ten mid, ten late)
    # --- early
    Alloy("hearthfire_cinnabar", "Hearthfire Cinnabar", ('blazing_crystal', 'cinnabar'), ('powah', 'alltheores'), "minecraft:blaze_powder", ('F49600', 'B4263C')),
    Alloy("frostpulse_steel", "Frostpulse Steel", ('froststeel', 'pulsating_crystal'), ('undergarden', 'enderio'), "minecraft:packed_ice", ('90B9E0', '0D938D')),
    Alloy("chrono_gold", "Chrono Gold", ('artronic_gold', 'time_crystal'), ('timevortex', 'justdirethings'), "minecraft:clock", ('EE921A', '17E517')),
    Alloy("moonsilver", "Moonsilver", ('arcane_silver', 'moonstone_shard'), ('voidinspire', 'pastel'), "minecraft:glow_ink_sac", ('604C83', '4A9EFF')),
    Alloy("ambergild", "Ambergild", ('arcane_gold', 'amber'), ('eidolon_repraised', 'thaumaturge'), "minecraft:honeycomb", ('F0B067', 'E27500')),
    Alloy("shadowquartz_copper", "Shadowquartz Copper", ('quartz_enriched_copper', 'black_quartz'), ('refinedstorage', 'actuallyadditions'), "minecraft:tinted_glass", ('C15B36', '415764')),
    Alloy("sourcesalt", "Sourcesalt", ('source_gem', 'salis'), ('ars_nouveau', 'thaumaturgetechcompats'), "minecraft:lapis_lazuli", ('941F90', 'C65FCB')),
    Alloy("fortune_crystal", "Fortune Crystal", ('prosperity', 'rock_crystal'), ('mysticalagriculture', 'astralsorcery'), "minecraft:rabbit_foot", ('597777', 'B4B4B4')),
    Alloy("arc_chrome", "Arc Chrome", ('chrome', 'charged_certus_quartz'), ('immersive_mechanical', 'ae2'), "minecraft:redstone_torch", ('C1DBFF', '8ABBEF')),
    Alloy("umbral_arcanite", "Umbral Arcanite", ('dark_gem', 'arcane_crystal'), ('evilcraft', 'forbidden_arcanus'), "minecraft:ink_sac", ('040404', '7065FF')),
    # --- mid
    Alloy("crimson_wyrmstone", "Crimson Wyrmstone", ('red_geode', 'empowered_restonia_crystal'), ('wyrmroost', 'actuallyadditions'), "minecraft:fire_charge", ('DD1F18', 'E32400')),
    Alloy("hellbound_obsidian", "Hellbound Obsidian", ('obsidiansteel', 'demon_metal'), ('forbidden_arcanus', 'excessive_utilities'), "minecraft:magma_block", ('6D4E8D', 'FFD100')),
    Alloy("soulgilt", "Soulgilt", ('cthonic_gold', 'spirit_attuned_gem'), ('malum', 'occultism'), "minecraft:soul_torch", ('FAEA2E', 'A89CBA')),
    Alloy("celestial_concord", "Celestial Concord", ('celestial_crystal', 'celestigem'), ('astralsorcery', 'justdirethings'), "minecraft:spyglass", ('00639D', '37C5BB')),
    Alloy("runeforged_mithril", "Runeforged Mithril", ('dwarven_mithril', 'arcane_ingot'), ('embers', 'irons_spellbooks'), "minecraft:book", ('DCF5C1', '496FC2')),
    Alloy("shadow_utherium", "Shadow Utherium", ('utherium', 'shadow_gem'), ('undergarden', 'eidolon_repraised'), "minecraft:wither_rose", ('DC584A', 'B240FF')),
    Alloy("chaos_slimesteel", "Chaos Slimesteel", ('pink_slime', 'randomium'), ('industrialforegoing', 'randomium'), "minecraft:slime_ball", ('C073C1', 'C03BBB')),
    Alloy("mana_iridium", "Mana Iridium", ('iridium', 'mana_diamond'), ('alltheores', 'botania'), "minecraft:prismarine_crystals", ('675D58', '00E4E5')),
    Alloy("spirit_dynamo", "Spirit Dynamo", ('energite', 'spirited_crystal'), ('oritech', 'powah'), "minecraft:redstone_block", ('BF00FF', '00FC00')),
    Alloy("vortex_steel", "Vortex Steel", ('zeiton_steel', 'ianthium'), ('timevortex', 'projectexpansion'), "minecraft:chorus_fruit", ('586C7A', '783BA4')),
    # --- late
    Alloy("elder_gaiasteel", "Elder Gaiasteel", ('forgotten_metal', 'gaia'), ('undergarden', 'botania'), "minecraft:totem_of_undying", ('28AB8A', '0F0F0F')),
    Alloy("primordial_ichorium", "Primordial Ichorium", ('primordial_pearl', 'ichorium'), ('thaumaturge', 'thaumaturge_tinkerer'), "minecraft:ghast_tear", ('F08A5C', 'E06D1B')),
    Alloy("collapsar_steel", "Collapsar Steel", ('dwarf_star_alloy', 'duratium'), ('timevortex', 'oritech'), "minecraft:netherite_scrap", ('504A7A', '412D5C')),
    Alloy("nitroflame_dragonsteel", "Nitroflame Dragonsteel", ('nitro_crystal', 'dragonsteel_fire'), ('powah', 'iceandfire'), "minecraft:tnt", ('970000', 'E04029')),
    Alloy("umbral_mithminite", "Umbral Mithminite", ('arcanus_dark_matter', 'mithminite'), ('forbidden_arcanus', 'thaumadditions'), "minecraft:sculk_catalyst", ('360048', '5F0033')),
    Alloy("imperial_perfection", "Imperial Perfection", ('imperium', 'perfect_buddysteel'), ('mysticalagriculture', 'buddycards'), "minecraft:golden_apple", ('0092F4', 'FB8462')),
    Alloy("wyrmheart_gobber", "Wyrmheart Gobber", ('purple_geode', 'gobber_nether'), ('wyrmroost', 'gobber2'), "minecraft:blaze_rod", ('E01BED', 'FF714E')),
    Alloy("prescient_emerald", "Prescient Emerald", ('prescient_crystal', 'empowered_emeradic_crystal'), ('enderio', 'actuallyadditions'), "minecraft:emerald_block", ('5CCE89', '47CF43')),
    Alloy("chaotic_violet_matter", "Chaotic Violet Matter", ('chaos_heart', 'violet_matter'), ('draconicadditions', 'projectexpansion'), "minecraft:end_crystal", ('212121', '6A00DC')),
    Alloy("matrix_unobtainium", "Matrix Unobtainium", ('crystal_matrix', 'unobtainium'), ('avaritia', 'allthemodium'), "minecraft:beacon", ('4FC1A4', '6C1CE1')),
    # 0.31: thirty more, mostly three and four metals in new mixes (ten early, ten mid, ten late)
    # --- early
    Alloy("gearwright_alloy", "Gearwright Alloy", ('chrome', 'andesite_alloy', 'ferricore'), ('immersive_mechanical', 'create', 'justdirethings'), "minecraft:copper_ingot", ('C1DBFF', '829789', 'B3E8DE')),
    Alloy("sanctum_silver", "Sanctum Silver", ('arcane_silver', 'hallowed_gold', 'thaumium'), ('voidinspire', 'malum', 'thaumaturge'), "minecraft:glow_berries", ('604C83', 'D97F28', '625197')),
    Alloy("solar_ember", "Solar Ember", ('blazegold', 'artronic_gold', 'blazing_crystal'), ('justdirethings', 'timevortex', 'powah'), "minecraft:fire_charge", ('E99053', 'EE921A', 'F49600')),
    Alloy("frostcircuit_steel", "Frostcircuit Steel", ('froststeel', 'energized_steel', 'charged_certus_quartz'), ('undergarden', 'powah', 'ae2'), "minecraft:snowball", ('90B9E0', 'BA9566', '8ABBEF')),
    Alloy("mossbound_iron", "Mossbound Iron", ('wrought_iron', 'manasteel', 'prosperity'), ('twilightforest', 'botania', 'mysticalagriculture'), "minecraft:moss_block", ('636363', '3A63DA', '597777')),
    Alloy("skyglass", "Skyglass", ('rock_crystal', 'moonstone_shard', 'zanite'), ('astralsorcery', 'pastel', 'aether'), "minecraft:feather", ('B4B4B4', '4A9EFF', '7A36E0')),
    Alloy("grimsteel", "Grimsteel", ('soularium', 'dark_gem', 'black_quartz'), ('enderio', 'evilcraft', 'actuallyadditions'), "minecraft:bone", ('AB8A60', '040404', '415764')),
    Alloy("quadrivium_gold", "Quadrivium Gold", ('arcane_gold', 'deorum', 'salis', 'source_gem'), ('eidolon_repraised', 'forbidden_arcanus', 'thaumaturgetechcompats', 'ars_nouveau'), "minecraft:book", ('F0B067', 'EBB02F', 'C65FCB', '941F90')),
    Alloy("pulse_quartz_copper", "Pulse Quartz Copper", ('quartz_enriched_copper', 'pulsating_crystal', 'time_crystal'), ('refinedstorage', 'enderio', 'justdirethings'), "minecraft:comparator", ('C15B36', '0D938D', '17E517')),
    Alloy("bulwark_steel", "Bulwark Steel", ('wrought_iron', 'chrome', 'energized_steel', 'certus_quartz'), ('twilightforest', 'immersive_mechanical', 'powah', 'ae2'), "minecraft:smooth_stone", ('636363', 'C1DBFF', 'BA9566', '8ABBEF')),
    # --- mid
    Alloy("runic_starsteel", "Runic Starsteel", ('starmetal', 'mithril', 'mana_diamond'), ('astralsorcery', 'irons_spellbooks', 'botania'), "minecraft:amethyst_shard", ('3299FF', '99CDD9', '00E4E5')),
    Alloy("netherveil_steel", "Netherveil Steel", ('soul_stained_steel', 'void_metal', 'iesnium', 'shadow_gem'), ('malum', 'thaumaturge', 'occultism', 'eidolon_repraised'), "minecraft:soul_lantern", ('CE7CEE', '432469', '59A4A0', 'B240FF')),
    Alloy("quantum_iridite", "Quantum Iridite", ('iridium', 'zeiton_steel', 'energite'), ('alltheores', 'timevortex', 'oritech'), "minecraft:redstone_block", ('675D58', '586C7A', 'BF00FF')),
    Alloy("infernal_dawnsteel", "Infernal Dawnsteel", ('dawnstone', 'demon_metal', 'red_geode'), ('embers', 'excessive_utilities', 'wyrmroost'), "minecraft:magma_cream", ('FFB648', 'FFD100', 'DD1F18')),
    Alloy("verdant_knightsteel", "Verdant Knightsteel", ('knightly_ingot', 'prudentium', 'elementium'), ('twilightforest', 'mysticalagriculture', 'botania'), "minecraft:emerald", ('E7FCCD', '00D61C', 'C543A8')),
    Alloy("zephyr_celestium", "Zephyr Celestium", ('celestigem', 'gravitite', 'spirited_crystal'), ('justdirethings', 'aether', 'powah'), "minecraft:phantom_membrane", ('37C5BB', 'AD2AA2', '00FC00')),
    Alloy("dreadbastion_alloy", "Dreadbastion Alloy", ('malignant_pewter', 'dark_steel', 'ancient_metal', 'obsidiansteel'), ('malum', 'enderio', 'cataclysm', 'forbidden_arcanus'), "minecraft:crying_obsidian", ('8108E5', '807882', 'D0A953', '6D4E8D')),
    Alloy("prismatic_chaos", "Prismatic Chaos", ('randomium', 'fluix', 'celestial_crystal'), ('randomium', 'ae2', 'astralsorcery'), "minecraft:rabbit_foot", ('C03BBB', 'FF80D7', '00639D')),
    Alloy("spellwoven_zeiton", "Spellwoven Zeiton", ('arcane_ingot', 'zeiton', 'mithrillium', 'source_gem'), ('irons_spellbooks', 'timevortex', 'thaumadditions', 'ars_nouveau'), "minecraft:lapis_block", ('496FC2', '4FA3BD', '358EB0', '941F90')),
    Alloy("bouncing_gildsteel", "Bouncing Gildsteel", ('pink_slime', 'ianthium', 'cthonic_gold'), ('industrialforegoing', 'projectexpansion', 'malum'), "minecraft:slime_block", ('C073C1', '783BA4', 'FAEA2E')),
    # --- late
    Alloy("stormbloom_dragonsteel", "Stormbloom Dragonsteel", ('dragonsteel_lightning', 'terrasteel', 'nitro_crystal'), ('iceandfire', 'botania', 'powah'), "minecraft:lightning_rod", ('EBB9DB', '2BB93B', '970000')),
    Alloy("glacial_gaiasteel", "Glacial Gaiasteel", ('dragonsteel_ice', 'gaia'), ('iceandfire', 'botania'), "minecraft:blue_ice", ('3AFFC8', '0F0F0F')),
    Alloy("umbral_eclipse", "Umbral Eclipse", ('eclipse_alloy', 'ghost_ingot', 'charged_void_metal', 'purple_geode'), ('justdirethings', 'iceandfire', 'voidinspire', 'wyrmroost'), "minecraft:ender_eye", ('6D9195', '68E1B7', '432469', 'E01BED')),
    Alloy("event_horizon_alloy", "Event Horizon Alloy", ('duratium', 'bedrockium', 'dwarf_star_alloy', 'neutronium'), ('oritech', 'excessive_utilities', 'timevortex', 'avaritia'), "minecraft:heavy_core", ('412D5C', 'B5B5B5', '504A7A', 'AEB2CD')),
    Alloy("wyrmflame_draconium", "Wyrmflame Draconium", ('draconium', 'pyrium', 'fiery_ingot'), ('draconicevolution', 'irons_spellbooks', 'twilightforest'), "minecraft:dragon_breath", ('4C0E80', 'D6AF39', 'FBAD24')),
    Alloy("ichorglass_matrix", "Ichorglass Matrix", ('crystal_matrix', 'ichorium', 'primordial_pearl'), ('avaritia', 'thaumaturge_tinkerer', 'thaumaturge'), "minecraft:end_crystal", ('4FC1A4', 'E06D1B', 'F08A5C')),
    Alloy("bountiful_insanite", "Bountiful Insanite", ('insanium', 'perfect_buddysteel', 'empowered_emeradic_crystal'), ('mysticalagradditions', 'buddycards', 'actuallyadditions'), "minecraft:enchanted_golden_apple", ('960CF2', 'FB8462', '47CF43')),
    Alloy("doomforged_matter", "Doomforged Matter", ('cursium', 'forgotten_metal', 'dark_matter'), ('cataclysm', 'undergarden', 'projecte'), "minecraft:wither_skeleton_skull", ('39D2B2', '28AB8A', '3A173E')),
    Alloy("starborn_vibranium", "Starborn Vibranium", ('vibranium', 'gobber_end', 'starmetal'), ('allthemodium', 'gobber2', 'astralsorcery'), "minecraft:nether_star", ('26DE88', '33D29C', '3299FF')),
    Alloy("chaosforged_allthemodium", "Chaosforged Allthemodium", ('allthemodium', 'chaos_heart', 'awakened_draconium', 'red_matter'), ('allthemodium', 'draconicadditions', 'draconicevolution', 'projecte'), "minecraft:beacon", ('FF8B04', '212121', 'FFE000', 'FDE940')),
    # Epic Knights' steel (Silent Gear's Steel material: see EXTERNAL) with a knightly partner
    Alloy("templar_steel", "Templar Steel", ("hallowed_gold", "steel"), ("malum", "magistuarmory"),
          "minecraft:gold_nugget", ("F2D27A", "8E8E8E")),
    Alloy("sherwood_steel", "Sherwood Steel", ("steeleaf_ingot", "steel"), ("twilightforest", "magistuarmory"),
          "minecraft:oak_sapling", ("52873A", "8E8E8E")),
    Alloy("dragonslayer_steel", "Dragonslayer Steel", ("dragonsteel_fire", "steel"), ("iceandfire", "magistuarmory"),
          "minecraft:blaze_powder", ("E04029", "8E8E8E")),
    # 0.37: the most used mods (Create, Mekanism, Immersive Engineering, AE2, Botania, Ars Nouveau, Twilight Forest,
    # the Aether, Iron's Spellbooks, Powah). Early game
    Alloy("kinetic_brass", "Kinetic Brass", ("brass", "osmium"), ("create", "mekanism"),
          "minecraft:redstone", ("F2D458", "92A6B8")),
    Alloy("arcanists_steel", "Arcanist's Steel", ("manasteel", "source_gem"), ("botania", "ars_nouveau"),
          "minecraft:lapis_lazuli", ("4A8AE8", "33EBCB")),
    Alloy("certus_electrum", "Certus Electrum", ("certus_quartz", "electrum"), ("ae2", "immersiveengineering"),
          "minecraft:quartz", ("C8E8F8", "D6E037")),
    Alloy("sylvan_zanite", "Sylvan Zanite", ("ironwood_ingot", "zanite"), ("twilightforest", "aether"),
          "minecraft:moss_block", ("5B674C", "8A5AD8")),
    # mid game
    Alloy("luminous_fluix", "Luminous Fluix", ("refined_glowstone", "fluix"), ("mekanism", "ae2"),
          "minecraft:glowstone_dust", ("FDE054", "9A5AE0")),
    Alloy("skyleaf_steel", "Skyleaf Steel", ("steeleaf_ingot", "gravitite"), ("twilightforest", "aether"),
          "minecraft:phantom_membrane", ("197C18", "D05AC8")),
    Alloy("runic_elementium", "Runic Elementium", ("arcane_ingot", "elementium"), ("irons_spellbooks", "botania"),
          "minecraft:amethyst_shard", ("5A8AD8", "E87AC8")),
    # late game (Silent Gear's own Refined Obsidian is far above the curve, so it only goes into late alloys)
    Alloy("terran_bulwark", "Terran Bulwark", ("terrasteel", "refined_obsidian", "steel"),
          ("botania", "mekanism", "immersiveengineering"), "minecraft:emerald_block", ("5AD85A", "665482", "8E8E8E")),
    Alloy("bastion_knightmetal", "Bastion Knightmetal", ("knightly_ingot", "refined_obsidian"),
          ("twilightforest", "mekanism"), "minecraft:heavy_core", ("CCD4C5", "665482")),
    Alloy("radiant_nitro", "Radiant Nitro", ("nitro_crystal", "refined_glowstone", "electrum"),
          ("powah", "mekanism", "immersiveengineering"), "minecraft:nether_star", ("E85050", "FDE054", "D6E037")),
    # endgame: past the usual cap (ENDGAME below)
    Alloy("neutronic_draconium", "Neutronic Draconium", ("neutronium", "awakened_draconium", "red_matter"),
          ("avaritia", "draconicevolution", "projecte"), "minecraft:nether_star", ("4A4A52", "F07A1E", "C01818")),
    Alloy("eternium", "Eternium", ("infinity", "unobtainium_vibranium_alloy", "awakened_supremium"),
          ("avaritia", "allthemodium", "mysticalagriculture"), "minecraft:heavy_core", ("F0F0F0", "3AD8A8", "FF5050")),
]

# Endgame alloys made from the strongest metals: the same rule as every alloy (the best parent's stats plus 8% from
# three metals), but not held under the top Allthemodium alloy, so they rival (Neutronic Draconium,
# just over Neutronium) or top (Eternium, just over Infinity) the endgame. They cost the rarest catalysts.
ENDGAME = {"neutronic_draconium", "eternium"}

# Alloys whose ingot uses the texture drawn by alloy_art.py instead of the one built in game from their metals'
# textures (AlloyFusionSource): pick per alloy whichever looks better
DRAWN = set()

# Per-alloy tuning of the texture built in game (AlloyFusionSource), where the defaults don't look their best:
#   base: the metal that gives the ingot shape and shading (default: the first ingot-shaped one), so the extras that
#         belong to that metal's own ingot sit where they should
#   colors: the metals the color flows through (default: all of them, in order)
#   max_shade: the brightest shade used, from 0 to 1 (default 1), to keep pale highlights from going white
#   details: the metals whose extras are laid on (default: all of them)
#   rainbow_rim: metals whose extra becomes an outline running through its colors by hue along the bar
#   base_texture: a texture (from the game or a mod) that gives the shape and shading instead of a parent, where no
#         parent is an ingot
FUSION_STYLE = {
    "quartzsteel": {"base_texture": "minecraft:item/iron_ingot"},
    # 0.27 alloys made only of gems and crystals take the iron ingot's shape too
    "nitroflame_dragonsteel": {"base_texture": "minecraft:item/iron_ingot", "details": []},   # fire dragonsteel is a burst
    "wyrmheart_gobber": {"base": "gobber_nether", "details": []},
    "hearthfire_cinnabar": {"base_texture": "minecraft:item/iron_ingot"},
    "shadowquartz_copper": {"base_texture": "minecraft:item/iron_ingot"},
    "umbral_arcanite": {"base_texture": "minecraft:item/iron_ingot"},
    "crimson_wyrmstone": {"base_texture": "minecraft:item/iron_ingot"},
    "soulgilt": {"base_texture": "minecraft:item/iron_ingot"},
    "celestial_concord": {"base_texture": "minecraft:item/iron_ingot"},
    "shadow_utherium": {"base_texture": "minecraft:item/iron_ingot"},
    "primordial_ichorium": {"base_texture": "minecraft:item/iron_ingot"},
    "prescient_emerald": {"base_texture": "minecraft:item/iron_ingot"},
    "chaotic_violet_matter": {"base_texture": "minecraft:item/iron_ingot"},
    # 0.31 alloys of gems and crystals only
    "skyglass": {"base_texture": "minecraft:item/iron_ingot"},
    "pulse_quartz_copper": {"base_texture": "minecraft:item/iron_ingot"},
    "zephyr_celestium": {"base_texture": "minecraft:item/iron_ingot"},
    "prismatic_chaos": {"base_texture": "minecraft:item/iron_ingot"},
    # dragonsteel isn't ingot-shaped: the other metal gives the shape, the dragonsteel its color
    "stormbloom_dragonsteel": {"base": "terrasteel", "details": []},
    "glacial_gaiasteel": {"base": "gaia", "colors": ["dragonsteel_ice"], "details": []},
    "ichorglass_matrix": {"base_texture": "minecraft:item/iron_ingot", "details": []},
    "chaosforged_allthemodium": {"colors": ["allthemodium", "awakened_draconium", "red_matter"], "details": []},
    "frostcircuit_steel": {"colors": ["froststeel", "charged_certus_quartz"]},   # andesite alloy is a chunk, certus a crystal
    "neutronic_draconium": {"colors": ["neutronium", "awakened_draconium"], "details": []},   # neutronium's pale rim
    "eternium": {"base": "unobtainium_vibranium_alloy", "colors": ["unobtainium_vibranium_alloy"],
                 "rainbow_rim": ["infinity"]},
    "frostforged_steel": {"max_shade": 0.72},
    "hellforged_steel": {"base": "ignitium", "colors": ["ignitium"]},     # ignitium's flames, Fiery's glow round it
    "stormcharged_steel": {"base": "energized_steel"},
    "abyssal_bedrockium": {"base": "ancient_metal"},                      # bedrockium's grain is noise recolored
    "wraithbound_iesnium": {"base": "malignant_pewter"},                  # its glow under its own ingot
    "endbound_alloy": {"base": "enderite", "colors": ["gobber_end", "enderite"]},   # its veins in dark metal
}

# Parents that another mod already melts (Productive Metalworks melts allthemodium into Allthemodium's own fluid):
# ingredient tag -> (mod, fluid, Foundry temperature). The fluid goes into c:molten_<metal> for the Gear Forge.
EXTERNAL_MOLTEN = {
    "c:ingots/allthemodium": ("allthemodium", "allthemodium:molten_allthemodium", 3000),
    "c:ingots/vibranium": ("allthemodium", "allthemodium:molten_vibranium", 3000),
    "c:ingots/unobtainium": ("allthemodium", "allthemodium:molten_unobtainium", 3000),
    "c:ingots/iridium": ("productivemetalworks", "productivemetalworks:molten_iridium", 1000),
    "c:ingots/steel": ("productivemetalworks", "productivemetalworks:molten_steel", 1000),
    "c:ingots/brass": ("productivemetalworks", "productivemetalworks:molten_brass", 1000),
    "c:ingots/osmium": ("productivemetalworks", "productivemetalworks:molten_osmium", 1000),
    "c:ingots/electrum": ("productivemetalworks", "productivemetalworks:molten_electrum", 1000),
    "c:ingots/refined_obsidian": ("productivemetalworks", "productivemetalworks:molten_refined_obsidian", 1000),
    "c:ingots/refined_glowstone": ("productivemetalworks", "productivemetalworks:molten_refined_glowstone", 1000),
}

BY_ID = {a.id: a for a in ALLOYS}


# Other mods' alloys that have no recipe of their own: the Gear Forge mixes them from their metals (equal amounts,
# two metal ingots per alloy ingot) into the molten metal add_metals.py adds for them, which casts into the mod's own
# ingot. Allthemodium's three alloys can only be turned into blocks and back, so this is the way to make them.
# (alloy id, its metals, the mods it needs, the ingot it casts into)
GEAR_FORGE_MIXES = [
    ("vibranium_allthemodium_alloy", ("vibranium", "allthemodium"), ("allthemodium",),
     "allthemodium:vibranium_allthemodium_alloy_ingot"),
    ("unobtainium_allthemodium_alloy", ("unobtainium", "allthemodium"), ("allthemodium",),
     "allthemodium:unobtainium_allthemodium_alloy_ingot"),
    ("unobtainium_vibranium_alloy", ("unobtainium", "vibranium"), ("allthemodium",),
     "allthemodium:unobtainium_vibranium_alloy_ingot"),
]
