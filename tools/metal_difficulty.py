"""How hard each mod metal is to get, from four things, and how much its traits are worth. balance.py uses both.

1. Source: where it comes from (ore, mob drop, structure chest, boss drop, fishing, farming, or crafted).
2. Ore rarity: for ores, how common they are and in which dimension.
3. Boss tier: for boss drops, how tough the boss is (1 mini-boss, 2 boss, 3 late boss, 4 final boss).
4. Recipe depth: how many crafting or processing steps it takes from the raw source to the ingot.

Read from the mods' jars (recipes, loot tables, ore generation: /home/claude/scripts/metal_analyze.py) and checked by
hand; entries marked "estimate" had no clear source in the data and follow the metal's stage. A "gate" adds for a
progression lock the four don't show (a magic system to set up first, tools of the tier before, a ritual).

  difficulty = source base + 0.25 per step past the first (at most +1) + gate, clamped to 1..5
  (a crafted material's base is its hardest ingredient's difficulty, and its steps count from that ingredient)
  + TIME (built-in waiting) + DANGER (a dangerous place), and at least a quarter point past what comes before it in
  its own mod (MOD_ORDER)
  source base: ore common 1, uncommon 1.5, rare 2, plus 0.5 in the Nether and 1 in the End or another dimension;
               mob 2, chest 2.5 (plus the dimension), fishing 2.5; boss tier 1 3, 2 3.75, 3 4.5, 4 5;
               crafted, farmed or machine-made: the difficulty of its hardest ingredient
"""

DIM = {"overworld": 0.0, "nether": 0.5, "end": 1.0, "mod": 1.0}
ORE = {"common": 1.0, "uncommon": 1.5, "rare": 2.0}
BOSS = {1: 3.0, 2: 3.75, 3: 4.5, 4: 5.0}

# id: (source, details, depth, gate, note)
#   ore: (dimension, rarity)   mob / chest: dimension   boss: (dimension, tier, boss)
#   crafted / farmed / machine: hardest ingredient's difficulty   fishing: None
METALS = {
    # Aether
    "gravitite": ("ore", ("mod", "uncommon"), 2, 0.0, "Aether ore, enchanted before smelting"),
    # Allthemodium
    "allthemodium": ('ore', ('mod', 'rare'), 1, 0.5, 'deep ore in the Mining dimension and the deep dark, needs a netherite pickaxe'),
    "vibranium": ('ore', ('nether', 'rare'), 1, 0.5, 'Nether ore, needs Allthemodium tools'),
    "unobtainium": ('ore', ('end', 'rare'), 1, 0.5, 'End ore, needs Vibranium tools'),
    "unobtainium_allthemodium_alloy": ('crafted', 3.75, 1, 0.0, 'molten unobtainium and allthemodium cast with a Piglich heart'),
    "unobtainium_vibranium_alloy": ('crafted', 3.75, 1, 0.0, 'molten unobtainium and vibranium cast with a Piglich heart'),
    "vibranium_allthemodium_alloy": ('crafted', 3.75, 1, 0.0, 'molten vibranium and allthemodium cast with a Piglich heart'),
    # All The Ores
    "iridium": ("ore", ("overworld", "rare"), 1, 0.0, "rare deep ore"),
    # Aquaculture
    "neptunium": ("fishing", None, 1, 0.0, "rare fishing loot (Neptune's Bounty)"),
    # Astral Sorcery
    "starmetal": ("crafted", 1.0, 2, 0.5, "iron changed by starlight"),
    # Avaritia
    "crystal_matrix": ('crafted', 3.75, 1, 0.75, 'nether stars and diamond lattice on the extreme crafting table'),
    "neutronium": ("machine", 4.0, 2, 0.0, "neutron collector, very slow"),
    "infinity": ('crafted', 4.5, 1, 0.5, 'infinity catalyst, crystal matrix and neutronium'),
    # Book of Dragons
    "gronckle_iron": ("mob", "overworld", 1, 1.0, "made by tamed Gronckle dragons; also in roost chests"),
    # Born in Chaos
    "dark_metal": ("mob", "overworld", 2, 0.0, "pieces dropped by Born in Chaos mobs"),
    # Botania
    "manasteel": ("crafted", 1.0, 1, 0.5, "iron in a mana pool"),
    "elementium": ('crafted', 1.5, 1, 0.5, 'manasteel traded through the elven portal'),
    "terrasteel": ('crafted', 2.0, 1, 1.0, 'manasteel, mana pearl and mana diamond on the Terrestrial Agglomeration Plate'),
    "gaia": ("boss", ("overworld", 3, "Gaia Guardian"), 1, 0.0, "terrasteel and Gaia Guardian life essence"),
    # Buddycards
    "buddysteel": ("crafted", 1.5, 1, 0.5, "iron, lapis and cards, charged"),
    "charged_buddysteel": ('crafted', 2.0, 1, 0.5, 'buddysteel charged with luminis and zylex'),
    "perfect_buddysteel": ('crafted', 2.5, 1, 0.5, 'charged buddysteel charged again with crimson luminis and void zylex'),
    "true_perfect_buddysteel": ('crafted', 3.0, 1, 0.5, 'perfect buddysteel given the last buddysteel charge'),
    # Cataclysm
    "ancient_metal": ('mob', 'overworld', 1, 0.5, 'dropped by koboletons, Kobolediator and Wadjet; also desert chests'),
    "black_steel": ('mob', 'overworld', 1, 0.5, 'dropped by draugr in the Frosted Prison; also Aptrgangr and chests'),
    "cursium": ("boss", ("overworld", 3, "Maledictus"), 1, 0.0, "dropped by Maledictus"),
    "enderite": ("boss", ("end", 2, "Ender Guardian"), 1, 0.0, "no way to get it in Cataclysm 3.33 (no recipe, drop or chest): kept as an End boss metal"),
    # Companions
    "relic_gold": ("boss", ("overworld", 2, "Sacred Pontiff"), 1, 0.0, "dropped by the Sacred Pontiff boss"),
    # Create
    "andesite_alloy": ("crafted", 1.0, 1, 0.0, "andesite and iron or zinc nuggets"),
    # Draconic Evolution
    "draconium": ("ore", ("end", "uncommon"), 1, 0.0, "End ore (rare in the Overworld)"),
    "awakened_draconium": ('boss', ('end', 3, 'Ender Dragon'), 1, 0.5, 'draconium fused with a dragon heart'),
    # Eidolon
    "arcane_gold": ('crafted', 2.0, 1, 0.25, 'gold, redstone and soul shards in the crucible'),
    "pewter": ("crafted", 1.0, 1, 0.0, "lead and iron alloy"),
    # Embers
    "dawnstone": ('crafted', 1.0, 1, 0.5, 'molten copper and gold in the mixer'),
    "dwarven_mithril": ('crafted', 1.5, 1, 1.0, 'Embers alchemy'),
    # Ender IO
    "conductive_alloy": ("crafted", 1.0, 1, 0.5, "copper and iron in the alloy smelter"),
    "dark_steel": ('crafted', 1.5, 1, 0.5, 'steel and obsidian in the alloy smelter'),
    "end_steel": ('crafted', 2.0, 1, 0.5, 'end stone, dark steel and obsidian'),
    "energetic_alloy": ('crafted', 1.5, 1, 0.5, 'electrum and conductive alloy'),
    "pulsating_alloy": ("crafted", 1.5, 1, 0.5, "iron and ender pearls"),
    "soularium": ("crafted", 1.5, 1, 0.5, "gold and soul sand"),
    "vibrant_alloy": ('crafted', 2.0, 1, 0.5, 'energetic alloy and ender pearls'),
    # Excessive Utilities
    "bedrockium": ("crafted", 2.0, 4, 0.0, "diamond blocks and many layers of compressed cobblestone"),
    "demon_metal": ("crafted", 1.5, 1, 0.0, "gold changed in the Nether"),
    "enchanted_metal": ("crafted", 1.0, 1, 0.5, "gold and lapis in the enchanter"),
    "evil_infused_iron": ("boss", ("nether", 2, "Wither (nether star)"), 1, 0.0, "iron and a nether star in the enchanter; withers are easy to farm later on"),
    "unstable_ingot": ('crafted', 2.0, 1, 0.5, 'diamond, iron and an activated division sigil'),
    # Forbidden Arcanus
    "deorum": ('crafted', 2.0, 1, 0.5, 'gold, arcane crystal dust and mundabitur dust'),
    "obsidiansteel": ('crafted', 2.0, 1, 0.5, 'obsidian, iron and an artisan relic in the clibano'),
    # Gobber
    "gobber": ('crafted', 2.0, 1, 0.0, 'a gobber glob from the ore, with a diamond, iron and gold'),
    "gobber_nether": ('crafted', 2.5, 1, 0.0, 'nether gobber glob, netherite scrap and a gobber ingot'),
    "gobber_end": ('crafted', 2.5, 1, 0.25, 'end gobber glob, a nether gobber ingot and chorus'),
    # Ice and Fire
    "dragonsteel_fire": ('boss', ('overworld', 3, 'fire dragon'), 1, 0.0, 'iron and fire dragon blood in the dragon forge'),
    "dragonsteel_ice": ('boss', ('overworld', 3, 'ice dragon'), 1, 0.0, 'iron and ice dragon blood in the dragon forge'),
    "dragonsteel_lightning": ('boss', ('overworld', 3, 'lightning dragon'), 1, 0.0, 'iron and lightning dragon blood in the dragon forge'),
    "ghost_ingot": ("mob", "overworld", 1, 1.0, "dropped by ghosts in graveyards"),
    # Immersive Mechanical / Immersive Engineering
    "chrome": ("ore", ("overworld", "common"), 1, 0.5, "common ore, smelted in the arc furnace"),
    "nichrome": ("crafted", 1.5, 1, 0.0, "chrome and nickel"),
    "constantan": ("crafted", 1.0, 1, 0.0, "copper and nickel"),
    "hop_graphite": ("crafted", 1.0, 3, 0.5, "coke pressed into high-order graphite"),
    # Industrial Foregoing
    "pink_slime": ("machine", 2.0, 2, 1.0, "pink slime from a mob farm, in the dissolution chamber"),
    # Iron's Spellbooks
    "arcane_ingot": ("boss", ("overworld", 1, "Dead King"), 1, 0.0, "Dead King's vault"),
    "mithril": ("ore", ("overworld", "uncommon"), 1, 0.25, "deep ore"),
    "pyrium": ("chest", "nether", 1, 0.5, "Nether citadel vault"),
    # Just Dire Things
    "ferricore": ('crafted', 1.0, 1, 0.25, 'iron blocks and goo'),
    "blazegold": ('crafted', 1.5, 1, 0.25, 'gold blocks and tier 2 goo'),
    "eclipse_alloy": ('crafted', 3.0, 1, 1.0, 'netherite blocks and tier 4 goo'),
    # Malum
    "hallowed_gold": ("crafted", 1.5, 1, 0.5, "gold and spirits in spirit infusion"),
    "soul_stained_steel": ('crafted', 2.0, 1, 0.5, 'iron, refined soulstone and spirits'),
    "malignant_pewter": ('crafted', 2.5, 1, 1.0, 'netherite scrap, null slate and malignant lead'),
    # Mystical Agriculture / Agradditions
    "inferium": ("farmed", 1.0, 1, 0.0, "essence farming, tier 1"),
    "prudentium": ('farmed', 1.75, 1, 0.0, 'essence farming, tier 2 (four inferium essence make one)'),
    "tertium": ('farmed', 2.5, 1, 0.0, 'essence farming, tier 3'),
    "imperium": ('farmed', 3.0, 1, 0.0, 'essence farming, tier 4'),
    "supremium": ('farmed', 3.5, 1, 0.0, 'essence farming, tier 5'),
    "awakened_supremium": ('farmed', 3.0, 1, 0.5, 'supremium awakened at the altar'),
    "insanium": ('farmed', 4.0, 1, 0.5, 'essence farming, tier 6 (Agradditions)'),
    "soulium": ("farmed", 1.5, 1, 0.0, "soul dust from mobs"),
    "prosperity": ("ore", ("overworld", "common"), 1, 0.0, "prosperity ore"),
    # Occultism
    "iesnium": ("ore", ("nether", "rare"), 1, 0.5, "hidden Nether ore, needs otherworld sight"),
    # Oritech
    "adamant": ("crafted", 2.0, 1, 0.5, "nickel and diamond in the foundry"),
    "energite": ('crafted', 2.0, 1, 0.5, 'nickel and fluxite'),
    "duratium": ('crafted', 2.75, 1, 0.5, 'platinum and netherite in the foundry'),
    "prometheum": ("crafted", 4.0, 4, 1.0, "the atomic forge: overcharged crystals and a heisenberg compensator"),
    # Powah
    "energized_steel": ("crafted", 1.0, 1, 0.5, "iron and gold in the energizing orb"),
    # ProjectE / ProjectExpansion
    "dark_matter": ('crafted', 3.0, 1, 0.5, 'aeternalis fuel and diamond blocks'),
    "red_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "magenta_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "pink_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "purple_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "violet_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "blue_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "cyan_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "green_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "lime_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "yellow_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "orange_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "white_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "fading_matter": ('crafted', 3.0, 1, 0.5, 'the matter ladder: the previous matter and its fuel'),
    "ianthium": ("ore", ("overworld", "common"), 1, 0.0, "common ore"),
    # Refined Storage
    "quartz_enriched_copper": ("crafted", 1.0, 1, 0.0, "copper and quartz"),
    "quartz_enriched_iron": ("crafted", 1.0, 1, 0.0, "iron and quartz"),
    # Thaumaturge and add-ons
    "thaumium": ("crafted", 1.0, 1, 0.5, "iron and aspects in the crucible"),
    "void_metal": ('crafted', 3.0, 1, 1.0, 'void seeds in the crucible (eldritch research)'),
    "mithrillium": ('crafted', 1.5, 1, 1.0, 'thaumium infused with amber, quicksilver, alumentum, fabric and salis mundus'),
    "adaminite": ('crafted', 4.0, 1, 0.5, 'mithrillium infused with two nether stars and a primordial pearl'),
    "mithminite": ('crafted', 4.0, 1, 0.5, 'adaminite infused with mithrillium and quicksilver'),
    "ichorium": ('crafted', 3.75, 2, 0.5, 'thaumium, diamond and ichor (a nether star infusion makes 8)'),
    "crimson_metal": ('crafted', 2.5, 1, 0.25, 'void metal infused with two crimson blades from cultist leaders'),
    "fibric": ('crafted', 2.5, 1, 0.25, 'void metal infused with taint fibre'),
    "rifting": ('crafted', 2.5, 1, 0.25, 'void metal in the crucible'),
    "salis": ('crafted', 2.5, 1, 0.0, 'void metal infused with salis mundus'),
    # Time Vortex
    "artronic_gold": ("crafted", 1.0, 1, 0.5, "gold, redstone and glowstone in the mixer"),
    "zeiton": ("ore", ("overworld", "rare"), 1, 0.0, "rare ore"),
    "zeiton_steel": ('crafted', 2.0, 1, 0.0, 'zeiton, iron and coal in the mixer'),
    "dwarf_star_alloy": ('crafted', 2.75, 1, 0.5, 'netherite, zeiton steel and an artron crystal in the forge'),
    # Twilight Forest
    "ironwood_ingot": ("crafted", 2.0, 1, 0.0, "liveroot, raw iron and gold"),
    "steeleaf_ingot": ("mob", "mod", 1, 0.0, "steeleaf from Twilight Forest leaves and mobs"),
    "knightly_ingot": ('boss', ('mod', 1, 'Knight Phantoms'), 1, 0.0, "armor shard clusters from the Knight Phantoms' stronghold"),
    "fiery_ingot": ("boss", ("mod", 2, "Hydra"), 1, 0.0, "fiery blood from the Hydra and iron"),
    "wrought_iron": ("chest", "mod", 2, 0.0, "only by uncrafting wrought iron fences or candelabras from Twilight Forest structures"),
    # Undergarden
    "cloggrum": ("ore", ("mod", "common"), 1, 0.0, "common Undergarden ore"),
    "froststeel": ("ore", ("mod", "uncommon"), 1, 0.0, "Undergarden ore in shiverstone"),
    "rogdorium": ("ore", ("mod", "rare"), 1, 0.0, "rare Undergarden ore"),
    "forgotten_metal": ("boss", ("mod", 2, "Forgotten Guardian"), 1, 0.0, "nuggets from the Forgotten Guardian in the catacombs"),
    # Void Inspire (no clear sources in the data: from the stage)
    "silverleaf": ('crafted', 1.5, 1, 0.75, 'thaumium infused with brass, rare earth and shimmerleaf'),
    "arcane_silver": ('crafted', 2.0, 1, 0.5, 'silverleaf infused with brass, thaumium and quicksilver'),
    "crimson_alloy": ('crafted', 2.5, 1, 0.5, 'a crimson shard (Crimson Cult) infused with rare earth and gold and cinnabar clusters'),
    "dream_metal": ('crafted', 3.0, 2, 0.5, 'dream crystal (three dream shards, one per solved Dream Workshop puzzle; needs Warp research and 30 personal warp) and silverleaf plates'),
    "charged_void_metal": ('crafted', 4.0, 1, 0.25, 'void metal infused with a primordial pearl and an Eldritch Guardian void shard'),
}


# Gems and crystals used as head materials, the same way (balance.py lifts them against the metals, so a
# difficulty 3 gem sits where a difficulty 3 metal does).
GEMS = {
    "amber": ("ore", ("overworld", "common"), 1, 0.0, "Thaumaturge ore; also in treasure chests"),
    "arcane_crystal": ("ore", ("overworld", "uncommon"), 1, 0.0, "deep Forbidden Arcanus ore"),
    "arcanus_dark_matter": ("crafted", 1.5, 1, 0.5, "edelwood logs smelted"),
    "artron_crystal": ("crafted", 1.5, 1, 0.5, "amethyst and huon dust in the forge; also crystal clusters"),
    "bismuth_crystal": ('crafted', 2.0, 1, 1.0, 'Pastel late game: bismuth clusters crushed under an anvil; also manor chests'),
    "black_quartz": ("ore", ("overworld", "common"), 1, 0.0, "common Actually Additions ore"),
    "blazing_crystal": ("crafted", 1.75, 1, 0.5, "blaze rods in the Powah energizing orb"),
    "blazing_quartz": ("ore", ("nether", "uncommon"), 1, 0.0, "Malum Nether ore"),
    "blue_geode": ("ore", ("overworld", "rare"), 1, 0.0, "rare deep Wyrmroost ore"),
    "carminite": ("crafted", 3.0, 1, 0.0, "borer essence and a ghast tear from the Dark Tower; also dropped by the Ur-Ghast"),
    "celestial_crystal": ('crafted', 2.0, 1, 0.5, 'rock crystal grown in liquid starlight, then attuned'),
    "celestigem": ('crafted', 2.0, 1, 0.5, 'tier 3 goo spreading onto diamond blocks'),
    "certus_quartz": ("ore", ("overworld", "uncommon"), 1, 0.0, "clusters in meteorites, then grown on budding quartz"),
    "chaos_heart": ("boss", ("end", 4, "Chaos Guardian"), 1, 0.0, "dropped by the Chaos Guardian"),
    "charged_certus_quartz": ('crafted', 1.5, 1, 0.5, 'certus quartz in the charger'),
    "cinnabar": ("ore", ("overworld", "common"), 1, 0.0, "common All The Ores ore"),
    "citrine_shard": ("ore", ("overworld", "common"), 1, 0.5, "Pastel ore, hidden until the Pastel progression shows it"),
    "corrupted_arcane_crystal": ('crafted', 1.5, 2, 0.75, 'no way to get it in Forbidden Arcanus 2.6.2 (nothing makes a corrupted obelisk): kept as a corrupted arcane crystal'),
    "cthonic_gold": ("ore", ("overworld", "rare"), 1, 0.0, "very rare deep Malum ore"),
    "dark_gem": ("ore", ("overworld", "common"), 1, 0.0, "common EvilCraft ore"),
    "dark_power_gem": ('crafted', 1.0, 1, 0.5, 'dark gem infused with blood'),
    "diamatine_crystal": ("crafted", 2.0, 1, 0.5, "diamond in the atomic reconstructor"),
    "dragonstone": ('crafted', 2.0, 1, 0.5, 'mana diamond traded through the elven portal'),
    "emeradic_crystal": ("crafted", 1.5, 1, 0.5, "emerald in the atomic reconstructor"),
    "empowered_diamatine_crystal": ('crafted', 2.0, 1, 0.75, 'diamatine crystal on the empowerer'),
    "empowered_emeradic_crystal": ('crafted', 1.5, 1, 0.75, 'emeradic crystal on the empowerer'),
    "empowered_enori_crystal": ('crafted', 1.0, 1, 0.75, 'enori crystal on the empowerer'),
    "empowered_palis_crystal": ('crafted', 1.0, 1, 0.75, 'palis crystal on the empowerer'),
    "empowered_restonia_crystal": ('crafted', 1.0, 1, 0.75, 'restonia crystal on the empowerer'),
    "empowered_void_crystal": ('crafted', 1.0, 1, 0.75, 'void crystal on the empowerer'),
    "ender_crystal": ('crafted', 2.0, 1, 0.25, 'vibrant crystal soul-bound with an enderman'),
    "enori_crystal": ("crafted", 1.0, 1, 0.5, "iron in the atomic reconstructor"),
    "enticing_crystal": ('crafted', 2.0, 1, 0.5, 'emerald soul-bound with a villager'),
    "fluix": ('crafted', 1.5, 1, 0.0, 'charged certus, redstone and quartz in water'),
    "fluorite": ("ore", ("overworld", "uncommon"), 1, 0.0, "Mekanism ore"),
    "fluxite": ("crafted", 2.0, 1, 0.5, "charged amethyst, or from platinum ore processing"),
    "luminous_crystal": ("mob", "overworld", 2, 0.0, "salvaged from rare affix gear"),
    "mana_diamond": ("crafted", 2.0, 1, 0.5, "diamond in a mana pool"),
    "moonstone_shard": ("ore", ("overworld", "uncommon"), 1, 1.0, "Pastel ore, hidden until late in the Pastel progression"),
    "myalite_crystal": ("ore", ("end", "common"), 1, 0.0, "crystals in the End highlands"),
    "niotic_crystal": ("crafted", 2.0, 1, 0.5, "diamond in the Powah energizing orb"),
    "nitro_crystal": ('crafted', 3.75, 1, 0.25, 'a nether star, redstone and blazing crystal blocks, energized'),
    "onyx_shard": ("ore", ("overworld", "uncommon"), 1, 1.0, "Pastel ore, hidden until the fusion shrine stage"),
    "palis_crystal": ("crafted", 1.0, 1, 0.5, "lapis in the atomic reconstructor"),
    "paltaeria": ("ore", ("end", "uncommon"), 1, 0.5, "Pastel ore"),
    "prescient_crystal": ('crafted', 3.0, 1, 0.5, 'vibrant crystal soul-bound with a shulker'),
    "primordial_pearl": ("chest", "overworld", 1, 1.5, "rare from Thaumaturge loot crates and urns"),
    "pulsating_crystal": ('crafted', 2.0, 1, 0.0, 'diamond and pulsating alloy nuggets'),
    "purple_geode": ("ore", ("end", "common"), 1, 0.0, "common Wyrmroost ore in the End"),
    "quicksilver": ("crafted", 1.0, 1, 0.5, "from cinnabar (Thaumaturge)"),
    "randomium": ("ore", ("overworld", "uncommon"), 1, 0.5, "ore that teleports away when mined"),
    "raw_brilliance": ("ore", ("overworld", "uncommon"), 1, 0.0, "Malum ore"),
    "red_geode": ("ore", ("nether", "common"), 1, 0.0, "Wyrmroost Nether ore"),
    "refined_soulstone": ("ore", ("overworld", "common"), 1, 0.0, "Malum ore"),
    "regalium": ("ore", ("mod", "uncommon"), 1, 0.0, "deep Undergarden ore"),
    "resonating_gem": ('crafted', 2.0, 1, 0.75, 'aquamarine infused with liquid starlight'),
    "restonia_crystal": ("crafted", 1.0, 1, 0.5, "redstone in the atomic reconstructor"),
    "rock_crystal": ("ore", ("overworld", "rare"), 2, 0.5, "rare deep ore, attuned at the altar"),
    "selenite": ("ore", ("overworld", "common"), 1, 0.0, "selenite clusters (Hexerei)"),
    "shadow_gem": ('crafted', 2.5, 1, 0.5, 'crucible: coal, ghast tear, death essence and soul shards'),
    "soul_shard": ("chest", "overworld", 1, 0.0, "Eidolon catacomb and lab chests"),
    "source_gem": ("crafted", 1.0, 1, 0.5, "amethyst or lapis in the imbuement chamber"),
    "spirit_attuned_gem": ("crafted", 2.0, 1, 0.5, "diamond in spirit fire"),
    "spirited_crystal": ('crafted', 2.0, 1, 0.75, 'emerald in the Powah energizing orb (tier 4)'),
    "stratine": ("ore", ("nether", "common"), 1, 0.5, "Pastel Nether ore"),
    "time_crystal": ('crafted', 3.0, 1, 0.5, 'tier 4 goo turns budding amethyst into budding time crystal'),
    "topaz_shard": ("ore", ("overworld", "common"), 1, 0.5, "Pastel ore"),
    "uraninite": ("ore", ("overworld", "uncommon"), 1, 0.0, "deep Powah ore"),
    "utherium": ("ore", ("mod", "uncommon"), 2, 0.5, "utheric clusters in the Undergarden, infused"),
    "vibrant_crystal": ('crafted', 2.0, 1, 0.0, 'emerald and vibrant alloy nuggets'),
    "void_crystal": ("crafted", 1.0, 1, 0.5, "coal in the atomic reconstructor"),
    "weather_crystal": ('crafted', 2.0, 1, 0.0, 'ender, pulsating and vibrant crystals'),
    "zanite": ("ore", ("mod", "common"), 1, 0.0, "common Aether ore"),
}


# Armor-only cloth and hide from bosses: only their armor stats are balanced (balance.py), against the metals' armor.
CLOTH = {
    "naga_scale": ("boss", ("mod", 1, "Naga"), 1, 0.0, "dropped by the Naga, the Twilight Forest's first boss"),
    "alpha_yeti_fur": ("boss", ("mod", 2, "Alpha Yeti"), 1, 0.0, "dropped by the Alpha Yeti"),
}


# Listed materials each crafted one is made from: its source score is never below theirs (the hardest one's
# difficulty), and its depth counts only the steps after that ingredient, so no step is counted twice.
FROM = {
    "elementium": ["manasteel"], "terrasteel": ["manasteel", "mana_diamond"], "dragonstone": ["mana_diamond"],
    "charged_buddysteel": ["buddysteel"], "perfect_buddysteel": ["charged_buddysteel"],
    "true_perfect_buddysteel": ["perfect_buddysteel"], "arcane_gold": ["soul_shard"],
    "end_steel": ["dark_steel"], "energetic_alloy": ["conductive_alloy"], "vibrant_alloy": ["energetic_alloy"],
    "gobber_nether": ["gobber"], "gobber_end": ["gobber_nether"], "energite": ["fluxite"],
    "duratium": ["adamant"], "red_matter": ["dark_matter"], "magenta_matter": ["red_matter"],
    "pink_matter": ["magenta_matter"], "purple_matter": ["pink_matter"], "violet_matter": ["purple_matter"],
    "blue_matter": ["violet_matter"], "cyan_matter": ["blue_matter"], "green_matter": ["cyan_matter"],
    "lime_matter": ["green_matter"], "yellow_matter": ["lime_matter"], "orange_matter": ["yellow_matter"],
    "white_matter": ["orange_matter"], "fading_matter": ["white_matter"],
    "infinity": ["crystal_matrix", "neutronium"],
    "unobtainium_allthemodium_alloy": ["unobtainium", "allthemodium"],
    "unobtainium_vibranium_alloy": ["unobtainium", "vibranium"],
    "vibranium_allthemodium_alloy": ["vibranium", "allthemodium"],
    "mithrillium": ["thaumium", "quicksilver", "amber"], "adaminite": ["mithrillium", "primordial_pearl"],
    "mithminite": ["adaminite", "mithrillium", "quicksilver"], "ichorium": ["thaumium"],
    "crimson_metal": ["void_metal"], "charged_void_metal": ["void_metal", "primordial_pearl"],
    "fibric": ["void_metal"], "rifting": ["void_metal"], "salis": ["void_metal"],
    "zeiton_steel": ["zeiton"], "dwarf_star_alloy": ["zeiton_steel", "artron_crystal"],
    "silverleaf": ["thaumium"], "arcane_silver": ["silverleaf", "quicksilver", "thaumium"],
    "dream_metal": ["silverleaf"], "soul_stained_steel": ["refined_soulstone"], "deorum": ["arcane_crystal"],
    "awakened_supremium": ["supremium"], "charged_certus_quartz": ["certus_quartz"],
    "fluix": ["charged_certus_quartz"], "empowered_diamatine_crystal": ["diamatine_crystal"],
    "empowered_emeradic_crystal": ["emeradic_crystal"], "empowered_enori_crystal": ["enori_crystal"],
    "empowered_palis_crystal": ["palis_crystal"], "empowered_restonia_crystal": ["restonia_crystal"],
    "empowered_void_crystal": ["void_crystal"], "celestial_crystal": ["rock_crystal"],
    "vibrant_crystal": ["vibrant_alloy"], "pulsating_crystal": ["pulsating_alloy"],
    "ender_crystal": ["vibrant_crystal"], "prescient_crystal": ["vibrant_crystal"],
    "weather_crystal": ["ender_crystal", "pulsating_crystal", "vibrant_crystal"],
    "nitro_crystal": ["blazing_crystal"], "dark_power_gem": ["dark_gem"], "quicksilver": ["cinnabar"],
    "nichrome": ["chrome"], "inferium": ["prosperity"],
    # gated by the tier before (its tools, or its essence)
    "vibranium": ["allthemodium"], "unobtainium": ["vibranium"], "prudentium": ["inferium"],
    "tertium": ["prudentium"], "imperium": ["tertium"], "supremium": ["imperium"], "insanium": ["supremium"],
}


# Built-in waiting (3): time a material makes you wait on top of its steps.
TIME = {
    "neutronium": (0.5, "the neutron collector makes one pile every few minutes"),
    "dream_metal": (0.5, "one dream shard a night, three a crystal"),
    "celestigem": (0.25, "goo spreads slowly"), "eclipse_alloy": (0.25, "goo spreads slowly"),
    "time_crystal": (0.25, "budding time crystal grows slowly"),
    "bismuth_crystal": (0.25, "bismuth clusters grow slowly"),
    "celestial_crystal": (0.25, "grows slowly in liquid starlight"),
}

# Danger (5): where getting it is dangerous beyond what its source already counts.
DANGER = {
    "black_steel": (0.25, "the Frosted Prison"), "ancient_metal": (0.25, "the Cursed Pyramid"),
    "soul_shard": (0.25, "Eidolon catacombs (wraiths, necromancers)"),
    "carminite": (0.25, "the Dark Tower"), "wrought_iron": (0.25, "Twilight Forest strongholds"),
    "ghost_ingot": (0.25, "haunted graveyards"), "allthemodium": (0.25, "the deep dark"),
    "crimson_metal": (0.25, "Crimson Cult knights"), "charged_void_metal": (0.25, "the Eldritch Guardian"),
}

# Place in its own mod (6): each mod's progression, earliest first. A material in a later step is at least a quarter
# point harder than the hardest material in the step before it.
MOD_ORDER = {
    "twilightforest": [["ironwood_ingot", "steeleaf_ingot"], ["naga_scale"], ["fiery_ingot"], ["knightly_ingot"],
                       ["carminite"], ["alpha_yeti_fur"]],
    "undergarden": [["cloggrum"], ["froststeel"], ["utherium", "regalium"], ["forgotten_metal"]],
    "aether": [["zanite"], ["gravitite"]],
    "botania": [["manasteel"], ["elementium"], ["terrasteel"], ["gaia"]],
    "powah": [["energized_steel"], ["blazing_crystal"], ["niotic_crystal"], ["spirited_crystal"], ["nitro_crystal"]],
    "malum": [["hallowed_gold"], ["soul_stained_steel"], ["malignant_pewter"]],
    "justdirethings": [["ferricore"], ["blazegold"], ["celestigem"], ["time_crystal", "eclipse_alloy"]],
    "pastel": [["topaz_shard", "citrine_shard"], ["onyx_shard"], ["moonstone_shard"], ["bismuth_crystal"]],
    "oritech": [["adamant", "fluxite"], ["energite"], ["duratium"], ["prometheum"]],
    "timevortex": [["artron_crystal", "zeiton"], ["zeiton_steel"], ["dwarf_star_alloy"]],
    "cataclysm": [["ancient_metal", "black_steel"], ["enderite"], ["cursium"]],
    "irons_spellbooks": [["mithril"], ["arcane_ingot"], ["pyrium"]],
    "voidinspire": [["silverleaf"], ["arcane_silver"], ["crimson_alloy", "dream_metal"], ["charged_void_metal"]],
    "thaumaturge": [["amber", "quicksilver"], ["thaumium"], ["void_metal"]],
    "eidolon": [["pewter"], ["arcane_gold"], ["shadow_gem"]],
    "astralsorcery": [["starmetal"], ["rock_crystal"], ["celestial_crystal"]],
}
AFTER = {}
for _steps in MOD_ORDER.values():
    for _i in range(1, len(_steps)):
        for _m in _steps[_i]:
            AFTER.setdefault(_m, []).extend(_steps[_i - 1])


def difficulty(mid, _seen=None):
    """1..5, or None for a material not listed."""
    entry = METALS.get(mid) or GEMS.get(mid) or CLOTH.get(mid)
    if entry is None:
        return None
    source, detail, depth, gate, _note = entry
    if source == "ore":
        base = ORE[detail[1]] + DIM[detail[0]]
    elif source in ("mob", "chest"):
        base = (2.0 if source == "mob" else 2.5) + DIM[detail]
    elif source == "boss":
        base = BOSS[detail[1]]
    elif source == "fishing":
        base = 2.5
    else:  # crafted, farmed, machine: its hardest ingredient
        base = detail
    # never easier than a listed material it is made from or gated by
    seen = (_seen or set()) | {mid}
    base = max([base] + [difficulty(f, seen) or 0 for f in FROM.get(mid, []) if f not in seen])
    total = base + min(1.0, 0.25 * max(0, depth - 1)) + gate + TIME.get(mid, (0,))[0] + DANGER.get(mid, (0,))[0]
    # and a quarter point past what comes before it in its own mod
    total = max([total] + [(difficulty(e, seen) or 0) + 0.25 for e in AFTER.get(mid, []) if e not in seen])
    return max(1.0, min(5.0, total))


# ---------------------------------------------------------------- trait value
# What one level of a head trait is worth, roughly in "a stat a bit better" units. Silent Gear's traits by what they
# do; every trait not listed (most of this mod's own special traits) counts 1.5 a level. Bad traits count against.
TRAIT_VALUE = {
    "unbreakable": 3.0, "soulbound": 1.5, "matter_mastery": 1.5, "fortunate": 1.5, "renew": 1.5,
    "magnetic": 1.0, "lucky": 1.0, "gold_digger": 1.0, "crushing": 1.0, "void_ward": 1.0, "bastion": 1.0,
    "second_wind": 1.0, "adamant": 1.0, "jagged": 1.0, "mighty": 1.0, "hard": 1.0, "sturdy": 1.0, "accelerate": 1.0,
    "holy": 1.0, "fiery": 1.0, "ancient": 1.0, "chilled": 1.0, "overreach": 1.0, "mana_mend": 1.0, "magmatic": 1.0,
    "withering": 1.0, "reach": 1.0, "bountiful_harvest": 1.0, "steadfast": 1.0, "experience_mend": 1.0,
    "emc_condensing": 1.0, "weakening": 1.0, "lucky_strike": 1.0,
    "malleable": 0.5, "lustrous": 0.5, "light": 0.5, "brilliant": 0.5, "organic": 0.5, "flexible": 0.5,
    "replant": 0.5, "essence_harvest": 0.5, "refractive": 0.5, "moonwalker": 0.5, "bonded": 0.5, "knockback": 0.5,
    "silver_bane": 0.5, "conductive": 0.5, "kitty_vision": 0.5, "swift_swim": 0.5, "flame_ward": 0.5,
    "heat_resistant": 0.5, "snow_walker": 0.3, "polished": 0.5,
    "cursed": -1.0, "heavy": -1.0, "brittle": -1.0, "crude": -0.5,
}


def trait_value(traits):
    """traits: the head's [{"trait": id, "level": n}] -> total value."""
    total = 0.0
    for t in traits:
        path = t["trait"].split(":")[-1]
        total += TRAIT_VALUE.get(path, 1.5) * t.get("level", 1)
    return total
