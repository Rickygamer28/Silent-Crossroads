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
  source base: ore common 1, uncommon 1.5, rare 2, plus the dimension (DIM: the Nether 0.5, the End 1.5, other
               mods' dimensions 0.75 to 1.5 by what it takes to get in);
               mob 2, chest 2.5 (plus the dimension), fishing 2.5; boss tier 1 3, 2 3.75, 3 4.5, 4 5;
               crafted, farmed or machine-made: the difficulty of its hardest ingredient
"""

# The End counts the Nether trip (blaze rods for the eyes), the stronghold and the Ender Dragon: its ores, mobs and
# chests are on the outer islands, which open only once the dragon is dead (2026-12: 1.0 left a common End ore level
# with a rare Overworld one). Boss drops are scored by their boss, not this.
# Other mods' dimensions, by what it takes to get in (read from their jars, 2026-12):
#   an Ender Pearl or a ride: the Bumblezone (a pearl thrown at a bee nest), the Undergarden (a catalyst of copper,
#     stone and an Ender Pearl), Antarchy (an ant from the Overworld to Elythia or Thoraxis; its deeper Cavaryn and
#     Underside hold its bosses, which are scored by the boss) .................................................. 0.75
#   a diamond, or glowstone from the Nether: Twilight Forest (a diamond into a flower-ringed pool), the Aether (a
#     glowstone frame lit with water) ......................................................................... 1.0
#   Allthemodium nuggets: the Mining dimension's teleport pad ............................................... 1.0
#   beating the Warden: the Otherside (lit with the Heart of the Deep, which only the Warden drops) .......... 1.25
#   the End, past the Ender Dragon (above) ................................................................... 1.5
#   a long mod's mid-game: Pastel's dimension (opened by breaking decayed bedrock) ........................... 1.5
DIM = {"overworld": 0.0, "nether": 0.5, "end": 1.5, "mod": 1.0,
       "bumblezone": 0.75, "undergarden": 0.75, "antarchy": 0.75, "twilight": 1.0, "aether": 1.0, "mining": 1.0,
       "otherside": 1.25, "pastel": 1.5}
# Dimensions whose own monsters spawn nearly everywhere, from their biome spawn lists (2026-12): the Undergarden (rot
# monsters and nargoyles in 19 of 20 biomes) and the Otherside (sculk monsters in 3 of 4). Getting anything there
# means fighting through them, so their ores, mob drops and chests add this; the Bumblezone and Pastel's dimension
# spawn mostly vanilla monsters, no worse than the Overworld at night, and the rest only in some biomes (whose
# dangerous places are in DANGER).
DIM_DANGER = {"undergarden": 0.25, "otherside": 0.25}
ORE = {"common": 1.0, "uncommon": 1.5, "rare": 2.0}
BOSS = {1: 3.0, 2: 3.75, 3: 4.5, 4: 5.0}
# Apotheosis world tiers (Haven, then Frontier for common affix gear, Ascent for an invader kill, Summit for the Wither,
# Pinnacle for the dragon): where each rarity's salvage material comes in for real
APOTH_TIER = {"haven": 1.25, "frontier": 2.0, "ascent": 2.75, "summit": 3.5, "pinnacle": 4.5}

# id: (source, details, depth, gate, note)
#   ore: (dimension, rarity)   mob / chest: dimension   boss: (dimension, tier, boss)
#   crafted / farmed / machine: hardest ingredient's difficulty   fishing: None
METALS = {
    # Aether
    "gravitite": ("ore", ("aether", "uncommon"), 2, 0.0, "Aether ore, enchanted before smelting"),
    # Allthemodium
    "allthemodium": ('ore', ("mining", 'rare'), 1, 0.5, 'deep ore in the Mining dimension and the deep dark, needs a netherite pickaxe'),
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
    "belzium": ("ore", ("end", "uncommon"), 1, 0.0, "a small ore in end stone (Dragons of Berk)"),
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
    "steeleaf_ingot": ("mob", "twilight", 1, 0.0, "steeleaf from Twilight Forest leaves and mobs"),
    "knightly_ingot": ('boss', ("twilight", 1, 'Knight Phantoms'), 1, 0.0, "armor shard clusters from the Knight Phantoms' stronghold"),
    "fiery_ingot": ("boss", ("twilight", 2, "Hydra"), 1, 0.0, "fiery blood from the Hydra and iron"),
    "wrought_iron": ("chest", "twilight", 2, 0.0, "only by uncrafting wrought iron fences or candelabras from Twilight Forest structures"),
    # Undergarden
    "cloggrum": ("ore", ("undergarden", "common"), 1, 0.0, "common Undergarden ore"),
    "froststeel": ("ore", ("undergarden", "uncommon"), 1, 0.0, "Undergarden ore in shiverstone"),
    "rogdorium": ("ore", ("undergarden", "rare"), 1, 0.0, "rare Undergarden ore"),
    "forgotten_metal": ("boss", ("undergarden", 2, "Forgotten Guardian"), 1, 0.0, "nuggets from the Forgotten Guardian in the catacombs"),
    # Void Inspire (no clear sources in the data: from the stage)
    "silverleaf": ('crafted', 1.5, 1, 0.75, 'thaumium infused with brass, rare earth and shimmerleaf'),
    "arcane_silver": ('crafted', 2.0, 1, 0.5, 'silverleaf infused with brass, thaumium and quicksilver'),
    "crimson_alloy": ('crafted', 2.5, 1, 0.5, 'a crimson shard (Crimson Cult) infused with rare earth and gold and cinnabar clusters'),
    "dream_metal": ('crafted', 3.0, 2, 0.5, "a dream crystal (one per solved Dream Workshop dream, after Warp research; Void Inspire 1.0.6 dropped the three "
                                             "dream shards) and silverleaf plates"),
    "charged_void_metal": ('crafted', 4.0, 1, 0.25, 'void metal infused with a primordial pearl and an Eldritch Guardian void shard'),
}


# Gems and crystals used as head materials, the same way (balance.py lifts them against the metals, so a
# difficulty 3 gem sits where a difficulty 3 metal does).
GEMS = {
    "sapphire": ("ore", ("overworld", "uncommon"), 1, 0.0, "sapphire ore, and ice dragon caves and roosts (Ice and Fire)"),
    "crimson_gem": ("crafted", 2.5, 1, 0.5, "the crucible: coal, a ghast tear, refined crimson and soul shards (Eidolon)"),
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
    "luminous_crystal": ("crafted", APOTH_TIER["ascent"], 1, 0.0, "salvaged from rare affix gear, common from the "
                                                                    "Ascent world tier"),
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
    "regalium": ("ore", ("undergarden", "uncommon"), 1, 0.0, "deep Undergarden ore"),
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
    "utherium": ("ore", ("undergarden", "uncommon"), 2, 0.5, "utheric clusters in the Undergarden, infused"),
    "vibrant_crystal": ('crafted', 2.0, 1, 0.0, 'emerald and vibrant alloy nuggets'),
    "void_crystal": ("crafted", 1.0, 1, 0.5, "coal in the atomic reconstructor"),
    "weather_crystal": ('crafted', 2.0, 1, 0.0, 'ender, pulsating and vibrant crystals'),
    "zanite": ("ore", ("aether", "common"), 1, 0.0, "common Aether ore"),
}


# Armor-only cloth and hide from bosses: only their armor stats are balanced (balance.py), against the metals' armor.
CLOTH = {
    "naga_scale": ("boss", ("twilight", 1, "Naga"), 1, 0.0, "dropped by the Naga, the Twilight Forest's first boss"),
    "alpha_yeti_fur": ("boss", ("twilight", 2, "Alpha Yeti"), 1, 0.0, "dropped by the Alpha Yeti"),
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
    "dream_metal": (0.25, "one dream crystal per solved dream, a night's sleep each"),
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
    "dragonsofberk": [["gronckle_iron"], ["belzium"]],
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
import compat_038 as _c38  # noqa: E402  (0.38: the eighteen new mods)
MOD_ORDER.update(_c38.DIFF_MOD_ORDER)
import compat_039 as _c39  # noqa: E402  (0.39: the twenty new mods)
MOD_ORDER.update(_c39.DIFF_MOD_ORDER)
AFTER = {}
for _steps in MOD_ORDER.values():
    for _i in range(1, len(_steps)):
        for _m in _steps[_i]:
            AFTER.setdefault(_m, []).extend(_steps[_i - 1])


# Materials only used for parts (rods, bindings, grips, cords, linings, coatings, tips, settings, fletchings) and the
# few armor-only hides among them, scored the same way. Their parts are balanced against every material with that
# part (balance.py part_targets).
PARTS = {
    "brutalfly_wing": ('mob', "antarchy", 1, 0.25, 'dropped by brutalflies (Antarchy)'),
    "chitin_spike": ('ore', ("antarchy", 'uncommon'), 1, 0.0, 'chitin spikes in Antarchy\'s dimensions, and amber'),
    "divine_pearl": ('crafted', 1.5, 1, 0.0, 'gold and amethyst, or priest houses (Iron\'s Spellbooks)'),
    "dragonskin": ('boss', ('end', 3, 'Ender Dragon'), 1, 0.0, 'extra loot from the Ender Dragon (Iron\'s Spellbooks)'),
    "elder_eye": ('boss', ('overworld', 1, 'Elder Guardian'), 1, 0.0, 'dropped by Elder Guardians (Upgrade Aquatic)'),
    "eye_of_the_storm": ('crafted', 3.0, 1, 0.0, 'a vortex charge and titanium (Antarchy)'),
    "frost_pearl": ('mob', "twilight", 1, 0.25, 'frost cultists, their portals and camps (Thaumic Twilight)'),
    "furious_pearl": ('mob', "twilight", 1, 0.25, 'furious skeletons, cult portals and camps (Thaumic Twilight)'),
    "gelum_gem": ('crafted', 4.0, 1, 0.5, 'infused in the Twilight Forest from the Neo-Crepusculum Crystal, arctic fur and a crepusculum shard (Thaumic Twilight)'),
    "guster_eye": ('mob', 'overworld', 1, 0.0, 'dropped by gusters in deserts (Alex\'s Mobs)'),
    "ignis_gem": ('crafted', 4.0, 1, 0.5, 'infused in the Twilight Forest from the Neo-Crepusculum Crystal, furious pearls and fiery blood (Thaumic Twilight)'),
    "imbued_bones": ('mob', 'overworld', 1, 0.5, 'dropped by giant skeletons in the catacombs (Eidolon)'),
    "large_nautilus_shell": ('mob', 'overworld', 1, 0.5, 'dropped by the shell beast (Hybrid Aquatic)'),
    "lucid_eye": ('mob', "antarchy", 1, 0.0, 'dropped by lucids, and in Underside ruins (Antarchy)'),
    "minotaur_horn": ('boss', ("twilight", 1, 'Minoshroom'), 1, 0.25, 'a 1 in 4 drop from the Minoshroom (Thaumic Twilight)'),
    "nyxite_spike": ('crafted', 2.5, 1, 0.0, 'cut from nyxite (Antarchy)'),
    "plague_pearl": ('mob', "twilight", 1, 0.25, 'plague readers, cult portals and camps (Thaumic Twilight)'),
    "raven_feather": ('mob', 'overworld', 1, 0.0, 'ravens (Twilight Forest, Eidolon)'),
    "resplendent_feather": ('mob', "pastel", 1, 0.25, 'clipped from kindlings (Pastel)'),
    "shed_snake_skin": ('mob', 'overworld', 1, 0.25, 'shed by snakes (Alex\'s Mobs)'),
    "utheric_shard": ('mob', "undergarden", 1, 0.0, 'rotlings and the other rot monsters (Undergarden)'),
    "void_worm_beak": ('boss', ('end', 2, 'Void Worm'), 1, 0.0, 'two mandibles from the Void Worm (Alex\'s Mobs)'),
    "withered_heart": ('mob', 'nether', 1, 0.25, 'dropped by wither skeletons (Eidolon)'),
    "wraith_heart": ('mob', 'overworld', 1, 0.25, 'dropped by wraiths (Eidolon)'),
    "zombie_heart": ('mob', 'overworld', 1, 0.0, 'zombie brutes and catacomb coffins (Eidolon)'),
    "bat_wing": ('mob', 'overworld', 1, 0.0, 'cut from bats with a knife (Miner\'s Delight)'),
    "big_snail_shell": ('crafted', 1.0, 1, 0.0, 'made from snail shells (Spawn)'),
    "canvas": ('crafted', 1.0, 1, 0.0, 'woven from straw (Farmer\'s Delight)'),
    "deer_antler": ('mob', "twilight", 1, 0.0, 'cut from Twilight Forest deer with a knife (Twilight Delight)'),
    "phantom_bone": ('boss', ("twilight", 2, 'Knight Phantom'), 1, 0.0, 'from the Knight Phantoms (Twilight Delight)'),
    "smokey_quartz": ('crafted', 1.5, 1, 0.5, 'quartz and coal, after research (Thaumaturge Tinkers)'),
    "snail_shell": ('mob', 'overworld', 1, 0.0, 'left by Spawn\'s snails'),
    "straw": ('farmed', 1.0, 1, 0.0, 'cut from grass and crops with a knife (Farmer\'s Delight)'),
    "witchcraft_bone": ('boss', ("twilight", 1, 'Twilight Lich'), 1, 0.0, 'from the Twilight Lich (Twilight Delight)'),
    "brood_claw_fossil": ('chest', "antarchy", 1, 0.25, "one of 11 fossils a Brood Womb gives once its bugs are beaten, or brushed from crystallized amber (Antarchy)"),
    "brood_scale_fossil": ('chest', "antarchy", 1, 0.25, "one of 11 fossils a Brood Womb gives once its bugs are beaten, or brushed from crystallized amber (Antarchy)"),
    "antzilla_pincer": ('boss', ("antarchy", 3, 'Antzilla'), 1, 0.0, 'dropped by Antzilla, summoned in Cavaryn with uranium blocks and a Fission Heart (Antarchy)'),
    "antzilla_scale": ('boss', ("antarchy", 3, 'Antzilla'), 1, 0.0, 'dropped by Antzilla, summoned in Cavaryn with uranium blocks and a Fission Heart (Antarchy)'),
    "fission_heart": ('boss', ("antarchy", 3, 'Antzilla'), 1, 0.25, 'a 1 in 4 drop from Antzilla, and what summons it again (Antarchy)'),
    "abjuration_essence": ('crafted', 1.5, 1, 0.0, 'imbuement: gems/source, fermented_spider_eye, sugar, milk_bucket'),
    "adaminite_fabric": ('crafted', 2.0, 1, 0.5, 'fabric infused with adaminite'),
    "aer_vis_crystal": ('ore', ('overworld', 'common'), 1, 0.5, 'vis crystal clusters, or infused (Thaumaturge)'),
    "aerial_pearl": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: iron_bars, ender_pearl, dielectric_paste'),
    "aerial_spirit": ('mob', 'overworld', 1, 0.25, 'spirits harvested from slain mobs (Malum scythe)'),
    "aerogel": ('crafted', 2.0, 1, 0.0, 'water and lava meeting in the Aether'),
    "agradditions_dragon_scale": ('boss', ('end', 3, 'Ender Dragon'), 1, 0.0, 'dropped by the Ender Dragon'),
    "air_essence": ('crafted', 1.5, 1, 0.0, 'imbuement: gems/source, feather, wilden_wing, arrows'),
    "algae": ('crafted', 1.0, 1, 0.0, 'fishing junk'),
    "ambrosium": ('ore', ("aether", 'common'), 1, 0.0, 'common Aether ore'),
    "amethyst_crab_shell": ('mob', 'overworld', 1, 0.0, 'dropped by amethyst_crab'),
    "amphithere_feather": ('mob', 'overworld', 1, 0.0, 'dropped by amphithere'),
    "antimatter": ('machine', 4.0, 1, 0.5, 'the supercritical phase shifter (Mekanism endgame)'),
    "antlion_fur": ('mob', 'overworld', 1, 0.0, 'antlions (Companions)'),
    "aqua_vis_crystal": ('ore', ('overworld', 'common'), 1, 0.5, 'vis crystal clusters, or infused (Thaumaturge)'),
    "aqueous_spirit": ('mob', 'overworld', 1, 0.25, 'spirits harvested from slain mobs (Malum scythe)'),
    "arcane_dragon_scale": ('boss', ('end', 3, 'Ender Dragon'), 1, 0.0, "added to the Ender Dragon's loot and End chests"),
    "arcane_essence": ('crafted', 1.5, 1, 0.0, 'common in loot chests; also from scrolls'),
    "arcane_spirit": ('mob', 'overworld', 1, 0.25, 'spirits harvested from slain mobs (Malum scythe)'),
    "arctic_fur": ('mob', "twilight", 1, 0.0, 'dropped by winter_wolf, yeti'),
    "armor_shard": ('mob', "twilight", 1, 0.0, 'dropped by blockchain_goblin, helmet_crab, lower_goblin_knight'),
    "ash": ('ore', ('overworld', 'common'), 1, 0.0, 'basalt ash and burning mobs'),
    "ashen_fabric": ('crafted', 1.5, 1, 0.5, 'Embers alchemy'),
    "atomic_alloy": ('crafted', 2.5, 1, 0.0, 'reinforced alloy and refined obsidian'),
    "awakened_feather": ('crafted', 1.5, 1, 0.5, 'a feather in spirit fire'),
    "basic_photovoltaic_cell": ('crafted', 1.25, 1, 0.0, 'Solar Flux cells 1-2: a mirror, glass, lapis and clay'),
    "basilisk_fang": ('boss', ('overworld', 1, 'basilisk'), 1, 0.0, 'dropped by basilisk'),
    "bear_fur": ('mob', 'overworld', 1, 0.0, 'dropped by grizzly_bear'),
    "bee_stinger": ('mob', 'overworld', 1, 0.25, 'Bumblezone bees'),
    "bison_fur": ('crafted', 2.0, 1, 0.0, 'bison fur strands'),
    "bison_fur_strand": ('mob', 'overworld', 1, 0.0, 'dropped by bison'),
    "black_pearl": ('ore', ('overworld', 'rare'), 1, 0.0, 'rarely from giant clams and oysters in the ocean, or traders (Hybrid Aquatic)'),
    "blank_thread": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: magebloom_fiber, nuggets/gold'),
    "blaze_cube": ('crafted', 2.5, 1, 0.5, 'ancient debris and blaze items on the extreme crafting table'),
    "blazing_bone": ('mob', 'nether', 1, 0.25, 'Nether mobs (Cataclysm)'),
    "blood_crystal_shard": ('ore', ("antarchy", 'rare'), 1, 0.0, 'rare blood crystal spires'),
    "blood_sac": ('mob', 'nether', 1, 0.0, 'dropped by crimson_mosquito_fly, crimson_mosquito_fly_full, crimson_mosquito_full'),
    "blue_crystal_fin": ('fishing', None, 1, 0.5, 'rare catch (Starcatcher)'),
    "bluff_rod": ('mob', 'overworld', 1, 0.0, 'dropped by bluff'),
    "bonded_leather": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: leather'),
    "bone_handle": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: dark_rod, dark_metal_nugget, bone'),
    "bone_heart": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: bone, fused_bone'),
    "borer_essence": ('mob', "twilight", 1, 0.0, 'towerwood borers in the Dark Tower'),
    "bottled_cloud": ('crafted', 1.0, 1, 0.0, 'a bottle filled high in the sky'),
    "brute_tusk": ('mob', "undergarden", 1, 0.0, 'dropped by brute'),
    "carbon_fibre": ('crafted', 1.5, 1, 0.5, 'coal in the centrifuge'),
    "celestial_pearl": ('crafted', 2.0, 1, 0.5, 'ender pearl infused with ichor'),
    "centipede_leg": ('mob', 'overworld', 1, 0.0, 'dropped by centipede_head'),
    "chains": ('crafted', 1.0, 1, 0.0, 'iron'),
    "chaos_fragment": ('boss', ('end', 3, 'Chaos Guardian'), 1, 0.0, "chaos crystal fragments on the Chaos Guardian's island"),
    "chaos_shard": ('boss', ('end', 4, 'Chaos Guardian'), 1, 0.0, "the Chaos Guardian's island"),
    "chitin_claw": ('mob', 'overworld', 1, 0.0, 'dropped by clawdian'),
    "cinder_essence": ('boss', ('overworld', 1, 'citadel_keeper'), 1, 0.0, 'dropped by citadel_keeper'),
    "cockatrice_eye": ('mob', 'overworld', 1, 0.0, 'dropped by cockatrice'),
    "cockroach_wing": ('mob', 'overworld', 1, 0.0, 'cockroach wing fragments'),
    "conjuration_essence": ('crafted', 1.5, 1, 0.0, 'imbuement: gems/source, wilden_horn, starbuncle_shards, book'),
    "copper_line": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: ingots/copper, fishing_line'),
    "corrupted_tear": ('crafted', 2.5, 1, 0.5, 'a ghast tear infused with blood'),
    "crab_claw": ('mob', 'overworld', 1, 0.0, 'dropped by coconut_crab'),
    "crab_leg": ('mob', 'overworld', 1, 0.0, 'dropped by crab'),
    "crab_shell": ('mob', 'overworld', 1, 0.0, 'dropped by crab'),
    "creaking_heart": ('ore', ('overworld', 'rare'), 1, 0.0, 'pale gardens'),
    "crepusculum_shard": ('crafted', 3.75, 1, 0.5, 'Hydra and Ur-Ghast trophies infused'),
    "crimson_eye": ('crafted', 2.0, 1, 0.25, 'ender eye infused with crimson alloy plates'),
    "critter_pearl": ('mob', 'overworld', 1, 0.0, 'clams (Critters and Companions)'),
    "crocodile": ('mob', 'overworld', 1, 0.0, 'dropped by crocodile'),
    "crystallized_blood": ('crafted', 1.5, 1, 0.25, 'rotten flesh smelted in the soul furnace with soul charges (Companions)'),
    "crystallized_coral": ('mob', 'overworld', 1, 0.0, 'dropped by coral_golem'),
    "cuttlebone": ('mob', 'overworld', 1, 0.0, 'dropped by cuttlefish'),
    "cyclops_eye": ('boss', ('overworld', 1, 'cyclops'), 1, 0.0, 'dropped by cyclopes'),
    "dark_metal_plate": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: monster_skin, dark_metal_ingot'),
    "dark_rod": ('mob', 'overworld', 1, 0.0, 'dropped by dark_vortex'),
    "dark_spike": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: dark_gem, ingots/iron'),
    "dark_stick": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: dark_gem, undead_planks'),
    "deadly_nadder_scale": ('mob', 'overworld', 1, 0.0, 'dropped by deadlynadder'),
    "deathworm_chitin": ('mob', 'overworld', 1, 0.0, 'dropped by deathworm_tan, deathworm_tan_giant'),
    "diamond_heart": ('mob', 'overworld', 1, 0.5, 'rare from stonelings'),
    "diamond_hook": ('crafted', 2.0, 1, 0.0, 'diamond and an iron hook'),
    "diamond_lattice": ('crafted', 2.5, 1, 0.0, 'diamond and netherite scrap'),
    "diamond_line": ('crafted', 2.0, 1, 0.0, 'diamond and fishing line'),
    "dielectric_rod": ('crafted', 1.5, 1, 0.0, 'crafting_shapeless: dielectric_rod_horizontal'),
    "disjunction_cloth": ('crafted', 2.5, 1, 0.5, 'thaumic fabric in the crucible, after research'),
    "divine_soulshard": ('boss', ('overworld', 2, 'fire_boss'), 1, 0.0, 'dropped by fire_boss'),
    "dragon_heart": ('boss', ('end', 3, 'Ender Dragon'), 1, 0.0, 'dropped by the Ender Dragon'),
    "dragon_horn": ('crafted', 3.0, 1, 0.0, 'crafting_shaped: dragonbone, stick'),
    "dragon_soul_crystal": ('crafted', 3.0, 1, 0.0, 'crafting_shaped: ender_eye, blue_geode'),
    "dragon_talon": ('crafted', 3.0, 1, 0.5, 'split from the Draconic Twinsword: two netherite swords, bloodstone and blood orchid at the fusion shrine (Pastel)'),
    "dragonbone": ('chest', 'overworld', 1, 0.5, 'dragon skeletons and dragons'),
    "dragonfly_wing": ('mob', 'overworld', 1, 0.0, 'dropped by dragonfly'),
    "drake_backplate": ('mob', 'overworld', 1, 0.0, 'dropped by overworld_drake'),
    "dread_shard": ('mob', 'overworld', 1, 0.0, 'dread mobs in mausoleums'),
    "dream_crystal": ('crafted', 3.0, 1, 0.5, 'three dream shards (Dream Workshop puzzles)'),
    "dreamwood_twig": ('crafted', 1.5, 1, 0.5, 'dreamwood from the elven portal'),
    "dried_kelp": ('crafted', 1.0, 1, 0.0, 'kelp, dried'),
    "driftwood": ('crafted', 1.0, 1, 0.0, 'fishing junk'),
    "dropbear_claw": ('mob', 'nether', 1, 0.0, 'dropped by dropbear'),
    "dying_ember": ('mob', 'nether', 1, 0.0, 'dropped by ignited_berserker'),
    "earth_essence": ('crafted', 1.5, 1, 0.0, 'imbuement: gems/source, ingots/iron, seeds, dirt'),
    "earthen_spirit": ('mob', 'overworld', 1, 0.25, 'spirits harvested from slain mobs (Malum scythe)'),
    "echo_shard": ('chest', 'overworld', 1, 0.0, 'ancient cities in the deep dark'),
    "edelwood": ('ore', ('overworld', 'uncommon'), 1, 0.0, 'edelwood trees'),
    "elastic_tendon": ('mob', 'overworld', 1, 0.0, 'dropped by murmur'),
    "elderscale": ('fishing', None, 1, 0.5, 'rare catch (Starcatcher)'),
    "eldritch_spirit": ('mob', 'overworld', 1, 0.5, 'spirits from endermen and other eldritch mobs (Malum scythe)'),
    "elite_photovoltaic_cell": ('crafted', 2.5, 1, 0.0, 'Solar Flux cells 5-6: the cell before, glowstone, diamond and emerald blocks'),
    "elokosa_paw": ('mob', 'overworld', 1, 0.25, 'dropped by the Elokosa, a paw for each moon phase (Mowzie\'s Mobs)'),
    "ember_crystal": ('machine', 1.5, 1, 0.0, 'the ember bore, or nine shards'),
    "ember_shard": ('machine', 1.5, 1, 0.0, 'the ember bore'),
    "emperor_scorpion_stinger": ('boss', ('overworld', 2, 'emperor_scorpion'), 1, 0.0, 'dropped by emperor_scorpion'),
    "emperors_cloth": ('chest', "twilight", 1, 0.0, 'Twilight Forest hedge mazes'),
    "emu_feather": ('mob', 'overworld', 1, 0.0, 'dropped by emu'),
    "enchanted_fabric": ('crafted', 2.0, 1, 0.0, 'infusion: fabric, ingot_thaumium, enchanted_string, plate_thaumium'),
    "enchanted_soul": ('mob', 'overworld', 1, 0.5, 'rare enchanted lost souls'),
    "enchanted_string": ('crafted', 1.5, 1, 0.5, 'the arcane workbench'),
    "ender_dragon_scale": ('boss', ('end', 3, 'Ender Dragon'), 1, 0.0, 'dropped by the Ender Dragon'),
    "ender_dragonbone": ('ore', ("pastel", 'rare'), 1, 0.5, 'dragon bones deep in Pastel\'s dimension, cracked with the cinderhearth'),
    "ender_pearl": ('mob', 'overworld', 1, 0.0, 'endermen'),
    "endest_pearl": ('crafted', 3.0, 1, 0.0, 'shaped_table: end_stones, neutron_ingot, ender_pearls, nether_stars'),
    "energized_core": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: lightning_focus, copper_block'),
    "esoteric_spool": ('crafted', 1.5, 1, 0.5, 'spirit infusion'),
    "essence_of_the_bees": ('crafted', 3.0, 1, 0.5, 'the reward for finishing the Queen\'s Desire quests (Bumblezone)'),
    "essence_of_the_storm": ('boss', ('overworld', 3, 'scylla'), 1, 0.0, 'dropped by scylla'),
    "ethereal_spirit": ('mob', 'overworld', 1, 0.0, 'Born in Chaos spirits'),
    "exanimate_essence": ('boss', ("twilight", 1, 'lich'), 1, 0.0, 'dropped by lich'),
    "farseer_arm": ('mob', 'overworld', 1, 0.5, 'rare farseers'),
    "fiery_blood": ('boss', ("twilight", 2, 'hydra'), 1, 0.0, 'dropped by hydra'),
    "fiery_tears": ('boss', ("twilight", 2, 'ur_ghast'), 1, 0.0, 'dropped by ur_ghast'),
    "final_star_shard": ('crafted', 4.5, 1, 0.5, 'a colossal star and a nether star'),
    "fire_dragon_heart": ('boss', ('overworld', 3, 'fire dragon'), 1, 0.0, 'dropped by fire dragons'),
    "fire_dragonscale": ('boss', ('overworld', 2, 'fire dragon'), 1, 0.0, 'fire dragons'),
    "fire_essence": ('crafted', 1.5, 1, 0.0, 'imbuement: gems/source, flint_and_steel, torch, gunpowder'),
    "fireproof_scalemail": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: dragon_scales, slime_ball'),
    "fish_bone": ('crafted', 1.0, 1, 0.0, 'fishing junk'),
    "fish_bones": ('mob', 'overworld', 1, 0.0, 'skelewags'),
    "fishing_line": ('crafted', 1.0, 1, 0.0, 'string'),
    "fluix_pearl": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: dusts/fluix, all_fluix, ender_pearls'),
    "flux_dust": ('crafted', 1.0, 1, 0.25, 'redstone burned on obsidian over bedrock'),
    "froststalker_horn": ('mob', 'overworld', 1, 0.0, 'dropped by froststalker, froststalker_spikes'),
    "frozen_bone": ('mob', 'overworld', 1, 0.0, 'dropped by additional_stray_loot'),
    "fused_bone": ('mob', 'overworld', 1, 0.25, 'dropped by Siamese Skeletons (Born in Chaos)'),
    "gadfly_eye": ('mob', 'overworld', 1, 0.0, 'dropped by bloody_gadfly'),
    "gaia_spirit": ('boss', ('overworld', 3, 'Gaia Guardian'), 1, 0.0, 'the Gaia Guardian'),
    "gazelle_horn": ('mob', 'overworld', 1, 0.0, 'dropped by gazelle'),
    "gem_dust": ('crafted', 1.5, 1, 0.0, 'salvaging: gem'),
    "glass_shard": ('crafted', 1.0, 1, 0.0, 'broken glass'),
    "glistering_honey_crystal": ('ore', ("bumblezone", 'uncommon'), 1, 0.25, 'Bumblezone crystals, taken with a gentle touch'),
    "glowstone_hook": ('crafted', 1.25, 1, 0.0, 'glowstone and an iron hook'),
    "glutton_fish_eye": ('mob', 'overworld', 1, 0.0, 'dropped by glutton_fish'),
    "godforged_pearl": ("crafted", APOTH_TIER["pinnacle"], 1, 0.0, "salvaged from mythic affix gear, which only drops "
                                                                    "from the Summit world tier and mostly in Pinnacle"),
    "gold_hook": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: nuggets/gold, iron_hook'),
    "golden_line": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: ingots/gold, fishing_line'),
    "golden_string": ('crafted', 1.5, 1, 0.0, 'crafting_shapeless: strings, nuggets/gold'),
    "goo": ('mob', "undergarden", 1, 0.0, 'dropped by scintling'),
    "great_naga_scale": ('crafted', 3.25, 1, 0.5, 'naga scale infused'),
    "gronckle_scale": ('mob', 'overworld', 1, 0.0, 'dropped by gronckle'),
    "hardened_blood_shard": ('crafted', 1.5, 1, 0.0, 'centrifuge_fluid: water, blood, undead_leaves'),
    "heart_of_the_deep": ('boss', ('overworld', 2, 'Warden'), 1, 0.0, 'the Warden (Deeper and Darker)'),
    "heart_of_the_sea": ('chest', 'overworld', 1, 0.0, 'buried treasure'),
    "heavy_hook": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: nuggets/iron, iron_hook'),
    "hemolymph_sac": ('mob', 'nether', 1, 0.5, 'warped moscos'),
    "hemp_fabric": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: fiber_hemp, rods/wooden'),
    "hemp_fiber": ('crafted', 1.0, 1, 0.0, 'cloche: seed, doublecrop, hemp, dirt'),
    "hercules_horn": ('mob', "antarchy", 1, 0.0, 'dropped by hercules_beetle, hercules_beetle_glimmer'),
    "hideous_zippleback_scale": ('mob', 'overworld', 1, 0.0, 'dropped by hideous_zippleback'),
    "hippogryph_talon": ('mob', 'overworld', 1, 0.0, 'dropped by hippogryph'),
    "hobgobbler_scale": ('mob', 'overworld', 1, 0.0, 'dropped by hobgobbler'),
    "hogskin": ('mob', 'nether', 1, 0.0, 'hoglins'),
    "honey_crystal": ('ore', ("bumblezone", 'common'), 1, 0.0, 'Bumblezone honey crystals'),
    "hound_leader_fang": ('mob', 'overworld', 1, 0.25, 'dire hound leaders'),
    "hydra_fang": ('boss', ('overworld', 2, 'hydra'), 1, 0.0, 'hydras'),
    "hydra_heart": ('boss', ('overworld', 2, 'hydra'), 1, 0.0, 'hydras'),
    "ice_crystal": ('boss', ('overworld', 2, 'frostmaw'), 1, 0.0, 'dropped by frostmaw'),
    "ice_dragon_heart": ('boss', ('overworld', 3, 'ice dragon'), 1, 0.0, 'dropped by ice dragons'),
    "ice_dragonscale": ('boss', ('overworld', 2, 'ice dragon'), 1, 0.0, 'ice dragons'),
    "ichor": ('crafted', 3.75, 1, 0.5, 'a nether star infusion makes eight'),
    "ichor_cloth": ('crafted', 3.0, 1, 0.0, 'arcane_workbench_shaped: ichor, aer, aqua, ordo'),
    "ichorcloth_rod": ('crafted', 3.0, 1, 0.0, 'infusion: rod_ichorcloth, praecantatio, lux, instrumentum'),
    "icy_fang": ('mob', 'overworld', 1, 0.0, 'dropped by ice_spider'),
    "ignis_vis_crystal": ('ore', ('overworld', 'common'), 1, 0.5, 'vis crystal clusters, or infused (Thaumaturge)'),
    "ignitium": ('boss', ('nether', 2, 'ignis'), 1, 0.0, 'dropped by ignis'),
    "infernal_ember": ('mob', 'overworld', 1, 0.0, 'dropped by infernal_spirit, lord_pumpkinhead_head, mr_pumpkin'),
    "infernal_spirit": ('mob', 'nether', 1, 0.25, 'spirits from Nether mobs (Malum scythe)'),
    "infinity_catalyst": ('crafted', 4.5, 1, 0.5, 'every singularity on the extreme crafting table'),
    "inflictor_gem": ('crafted', 2.0, 1, 0.0, 'alchemy: aspectus/dawnstone, aspectus/silver, aspectus/lead, ingots/dawnstone'),
    "infused_alloy": ('crafted', 1.0, 1, 0.25, 'copper and redstone infused'),
    "insect_chitin": ('mob', "antarchy", 1, 0.0, 'dropped by crawling_blight, skulking_fright, spit_bug'),
    "inspired_void_core": ('crafted', 4.0, 1, 0.0, 'no way to get it in Void Inspire 1.0.5 (no recipe, drop, chest or code): kept as a late void item'),
    "iron_hook": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: nuggets/iron'),
    "iron_line": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: ingots/iron, fishing_line'),
    "kangaroo_hide": ('mob', 'overworld', 1, 0.0, 'dropped by kangaroo'),
    "karkinos_claw": ('boss', ('overworld', 1, 'karkinos'), 1, 0.0, 'the karkinos'),
    "koboleton_bone": ('mob', 'overworld', 1, 0.0, 'dropped by kobolediator, koboleton'),
    "komodo_spit": ('mob', 'overworld', 1, 0.0, 'komodo dragons'),
    "kraken_tooth": ('boss', ("antarchy", 2, 'kraken'), 1, 0.0, 'the kraken'),
    "krampus_horn": ('boss', ('overworld', 1, 'krampus'), 1, 0.0, 'krampus'),
    "lacrima": ('chest', 'overworld', 1, 0.0, 'the acropolis (Scylla)'),
    "lava_crab_claw": ('fishing', None, 1, 0.25, 'lava fishing (Starcatcher)'),
    "lava_power_cell": ('boss', ('nether', 2, 'netherite_monstrosity'), 1, 0.0, 'dropped by netherite_monstrosity'),
    "lesser_soul_gem": ('crafted', 2.0, 1, 0.0, 'crucible: dusts/redstone, dusts/redstone, lapis_lazuli, lapis_lazuli'),
    "lifestealer_bone": ('boss', ('overworld', 1, 'lifestealer'), 1, 0.0, 'the lifestealer'),
    "lightning_dragon_heart": ('boss', ('overworld', 3, 'lightning dragon'), 1, 0.0, 'dropped by lightning dragons'),
    "lightning_dragonscale": ('boss', ('overworld', 2, 'lightning dragon'), 1, 0.0, 'lightning dragons'),
    "lionfish_spike": ('mob', 'overworld', 1, 0.0, 'lionfish (Cataclysm)'),
    "livingwood_twig": ('crafted', 1.25, 1, 0.0, 'livingwood from the pure daisy'),
    "lizzy_scale": ('mob', 'overworld', 1, 0.0, 'lizzies (Knight Quest)'),
    "lost_tentacle": ('mob', 'overworld', 1, 0.5, 'a fight between a cachalot whale and a giant squid'),
    "lucid_pearl": ('crafted', 3.0, 1, 0.0, 'crafting_shapeless: lucid_eye, ender_pearl'),
    "luminous_jelly": ('mob', 'overworld', 1, 0.0, 'dropped by lantern'),
    "lumisene": ('crafted', 1.0, 1, 0.0, 'glow berries'),
    "magebloom_fiber": ('farmed', 1.5, 1, 0.0, 'magebloom crops'),
    "magic_cloth": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: arcane_essence, wool'),
    "magma_cream": ('mob', 'nether', 1, 0.0, 'magma cubes'),
    "mana_pearl": ('crafted', 2.0, 1, 0.5, 'an ender pearl in a mana pool'),
    "mana_string": ('crafted', 1.5, 1, 0.0, 'mana_infusion: string'),
    "manaweave_cloth": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: mana_string'),
    "manipulation_essence": ('crafted', 1.5, 1, 0.0, 'imbuement: gems/source, stone_button, redstone, clock'),
    "manticore_wing": ('mob', "antarchy", 1, 0.0, 'manticores'),
    "mantis_claw": ('mob', "antarchy", 1, 0.0, 'dropped by alpha_mantis, alpha_mantis_glimmer, mantis'),
    "maze_slime": ('mob', "twilight", 1, 0.0, 'dropped by maze_slime'),
    "mermaids_gem": ('chest', 'overworld', 1, 0.5, 'Pastel structures'),
    "mimicream": ('mob', 'overworld', 1, 0.5, 'rare mimicubes'),
    "mithminite_fabric": ('crafted', 2.0, 1, 0.5, 'fabric infused with mithminite'),
    "mithminite_handle": ('crafted', 3.0, 1, 0.0, 'infusion: mithminite_weapon_design, mithminite_nugget, mithminite_plate, mithminite_ingot'),
    "mithril_weave": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: ingots/mithril, chain'),
    "monarch_scale": ('boss', ("antarchy", 2, 'king'), 1, 0.0, 'the king'),
    "monster_skin": ('mob', 'overworld', 1, 0.0, 'dropped by dire_hound_leader, dread_hound, dread_hound_not_despawn'),
    "monsterous_horn": ('boss', ('nether', 2, 'netherite_monstrosity'), 1, 0.0, 'dropped by netherite_monstrosity'),
    "monstrous_nightmare_scale": ('mob', 'overworld', 1, 0.0, 'dropped by monstrousnightmare'),
    "moon_stone": ('crafted', 2.0, 1, 0.0, 'shaped_unstable: unstable_ingot, lunar_reactive_dust'),
    "moose_antler": ('mob', 'overworld', 1, 0.0, 'moose'),
    "moss_paste": ('crafted', 1.0, 1, 0.0, 'moss'),
    "naga_fang": ('mob', 'overworld', 1, 0.5, "nagas in sea caves (Mowzie's Mobs)"),
    "nautilus_shell": ('mob', 'overworld', 1, 0.0, 'drowned, fishing and traders'),
    "nether_star": ('boss', ('nether', 2, 'Wither'), 1, 0.0, 'the Wither'),
    "nether_star_hook": ('crafted', 3.0, 1, 0.0, 'crafting_shapeless: diamond_hook, nether_stars'),
    "netherite_rod": ('crafted', 2.75, 1, 0.0, 'netherite ingots'),
    "night_fury_scale": ('mob', 'overworld', 1, 0.0, 'dropped by nightfury'),
    "light_fury_scale": ('mob', 'overworld', 1, 0.0, 'dropped by lightfury (4-7 a kill)'),
    "nightmare_claw": ('mob', 'overworld', 1, 0.0, 'dropped by nightmare_stalker'),
    "nightmare_scale": ('mob', "antarchy", 1, 0.0, 'nightmares'),
    "obsidian_hook": ('crafted', 1.5, 1, 0.0, 'obsidian and an iron hook'),
    "old_cloth": ('boss', ('overworld', 2, 'Sacred Pontiff'), 1, 0.0, 'dropped by the Sacred Pontiff boss (Companions)'),
    "ordo_vis_crystal": ('ore', ('overworld', 'common'), 1, 0.5, 'vis crystal clusters, or infused (Thaumaturge)'),
    "overcharged_crystal": ('crafted', 3.5, 1, 0.5, 'Oritech endgame'),
    "perditio_vis_crystal": ('ore', ('overworld', 'common'), 1, 0.5, 'vis crystal clusters, or infused (Thaumaturge)'),
    "permafrost_shard": ('chest', 'overworld', 1, 0.0, 'chests: captain_quarters'),
    "pewter_inlay": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: ingots/pewter'),
    "phantom_powder": ('mob', 'overworld', 1, 0.0, 'dropped by phantom_creeper_copy'),
    "photovoltaic_cell": ('crafted', 2.0, 1, 0.0, 'Solar Flux cells 3-4: the cell before, glowstone, obsidian, diamond and quartz blocks'),
    "phylactery_shard": ('boss', ('overworld', 2, 'Dead King'), 1, 0.0, "the Dead King's vault"),
    "piglich_heart": ('boss', ('nether', 2, 'Piglich'), 1, 0.0, 'the Piglich'),
    "pixie_dust": ('crafted', 1.5, 1, 0.0, 'elven_trade: mana_pearl'),
    "pixie_wings": ('mob', 'overworld', 1, 0.0, 'dropped by pixie'),
    "plastic": ('crafted', 2.0, 1, 0.5, 'HDPE pellets'),
    "poison_sac": ('mob', 'overworld', 1, 0.0, 'dropped by poisonous_libelle'),
    "primordial_scute": ('boss', ("antarchy", 2, 'toreterror'), 1, 0.0, 'the toreterror'),
    "prismarine_rod": ('crafted', 2.0, 1, 0.0, 'prismarine shards (guardians)'),
    "quartz_fiber": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: glass_blocks/cheap, all_quartz_dust'),
    "quartz_hook": ('crafted', 1.25, 1, 0.0, 'quartz and an iron hook'),
    "racoon_tail": ('mob', 'overworld', 1, 0.0, 'dropped by raccoon'),
    "ravager_hide": ('mob', 'overworld', 1, 0.25, 'ravagers in raids'),
    "red_string": ('crafted', 1.5, 1, 0.25, 'string, a redstone block, pixie dust and ender air (Botania)'),
    "red_thread": ('chest', "twilight", 1, 0.0, 'Twilight Forest labyrinth chests'),
    "redstone_hook": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: dusts/redstone, iron_hook'),
    "reinforced_alloy": ('crafted', 2.0, 1, 0.0, 'infused alloy and diamond'),
    "reinforced_echo_shard": ('crafted', 3.0, 1, 0.0, 'crafting_shaped: warden_carapace, echo_shard, phantom_membrane'),
    "resin": ('mob', 'overworld', 1, 0.0, 'creakings'),
    "resin_brick": ('crafted', 1.0, 1, 0.0, 'resin'),
    "resonance_shard": ('ore', ("pastel", 'rare'), 1, 0.5, 'Pastel\'s dimension'),
    "resonarium": ('ore', ("otherside", 'common'), 1, 0.25, 'Otherside ore'),
    "roadrunner_feather": ('mob', 'overworld', 1, 0.0, 'dropped by roadrunner'),
    "rocky_shell": ('mob', 'overworld', 1, 0.0, 'dropped by rocky_roller'),
    "rope": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: string'),
    "rose_quartz": ('crafted', 1.5, 1, 0.0, 'liquid_crystal_converting: unlocks/blocks/liquid_crystal, rose_quartz'),
    "rotten_flesh": ('crafted', 1.0, 1, 0.0, 'zombies drop it everywhere'),
    "sacred_spirit": ('mob', 'overworld', 1, 0.25, 'spirits harvested from slain mobs (Malum scythe)'),
    "sculk_bone": ('mob', "otherside", 1, 0.0, 'dropped by shattered'),
    "sculk_jaw": ('ore', ("otherside", 'uncommon'), 1, 0.0, 'sculk jaws in the Otherside'),
    "sea_serpent_fang": ('mob', 'overworld', 1, 0.75, 'sea serpents'),
    "sea_serpent_scale": ('mob', 'overworld', 1, 0.75, 'sea serpents'),
    "sea_urchin_spine": ('mob', 'overworld', 1, 0.0, 'dropped by sea_urchin'),
    "seed_of_chaos": ('mob', 'overworld', 1, 0.0, 'dropped by barrel_zombie, bonescaller, bonescaller_not_despawn'),
    "serpent_tooth": ('mob', 'nether', 1, 0.0, 'bone serpents in lava'),
    "serrated_shark_tooth": ('mob', 'overworld', 1, 0.25, 'sharks and seal gifts'),
    "shark_tooth": ('mob', 'overworld', 1, 0.0, 'sharks'),
    "shimmerstone_gem": ('ore', ('overworld', 'uncommon'), 1, 0.5, 'Pastel ore'),
    "shiny_scale": ('mob', 'overworld', 1, 0.0, 'dropped by hippocampus, siren'),
    "silk": ('mob', 'overworld', 1, 0.0, 'dropped by jumping_spider'),
    "siren_tear": ('mob', 'overworld', 1, 0.25, 'sirens'),
    "skrill_scale": ('mob', 'overworld', 1, 0.0, 'dropped by skrill'),
    "soul_bead": ('mob', 'nether', 1, 0.0, 'wraiths in soul sand valleys'),
    "soul_crystal": ('mob', "otherside", 1, 0.0, 'stalkers in the Otherside'),
    "soul_heart": ('mob', 'nether', 1, 0.0, 'soul vultures'),
    "soulscale": ('fishing', None, 1, 0.25, 'soul fishing (Tide)'),
    "soulwoven_silk": ('crafted', 2.25, 1, 0.5, 'string and wool infused with spirits'),
    "speed_stinger_scale": ('mob', 'overworld', 1, 0.0, 'dropped by speed_stinger'),
    "spell_cloth": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: manaweave_cloth, mana_pearl'),
    "spider_mandible": ('mob', 'overworld', 1, 0.25, 'mother spiders'),
    "spiked_scute": ('mob', 'overworld', 1, 0.25, 'shearing a mossy alligator snapping turtle'),
    "spiked_turtle_shell": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: spiked_scute, turtle_helmet'),
    "spikey_claws": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: dark_spike, ingots/iron'),
    "spiny_shell": ('mob', 'overworld', 1, 0.0, 'dropped by barrel_zombie, thornshell_crab'),
    "star_fragment": ('ore', ('overworld', 'uncommon'), 1, 0.5, 'shooting stars'),
    "steel_chainmail": ('crafted', 1.5, 1, 0.0, 'crafting_shaped: rings/steel'),
    "storm_stone": ('ore', ('overworld', 'uncommon'), 1, 0.25, 'storm stones left by lightning in thunderstorms'),
    "straddlite": ('mob', 'nether', 1, 0.0, 'straddlers'),
    "stymphalian_feather": ('mob', 'overworld', 1, 0.0, 'dropped by stymphalian_bird'),
    "sun_crystal": ('crafted', 2.0, 1, 0.0, 'diamond and glowstone charged in sunlight'),
    "supplementaries_flax": ('farmed', 1.0, 1, 0.0, 'flax crops'),
    "taint_fibre": ('ore', ('overworld', 'uncommon'), 1, 0.5, 'tainted land (Thaumaturge)'),
    "tanned_leather": ('crafted', 1.0, 1, 0.0, 'drying: treated_leather'),
    "tarantula_hawk_wing": ('mob', 'overworld', 1, 0.0, 'dropped by tarantula_hawk'),
    "tattered_cloth": ('mob', 'overworld', 1, 0.0, 'dropped by wraith'),
    "teleportation_core": ('crafted', 2.0, 1, 0.0, 'crafting_shaped: ender_pearls, alloys/atomic, gems/diamond, ingots/gold'),
    "termite_shard": ('mob', 'overworld', 1, 0.0, 'dropped by diamond_termite'),
    "terra_vis_crystal": ('ore', ('overworld', 'common'), 1, 0.5, 'vis crystal clusters, or infused (Thaumaturge)'),
    "terrible_terror_scale": ('mob', 'overworld', 1, 0.0, 'dropped by terrible_terror'),
    "thaumic_fabric": ('crafted', 1.5, 1, 0.25, 'wool and string at the arcane workbench'),
    "thrasher_tooth": ('mob', 'overworld', 1, 0.0, 'dropped by great_thrasher, thrasher'),
    "tigers_eye": ('chest', "antarchy", 1, 0.0, 'chests: generic, treasure'),
    "timeworn_fabric": ("crafted", APOTH_TIER["frontier"], 1, 0.0, "salvaged from uncommon affix gear (Frontier world "
                                                                   "tier)"),
    "treated_leather": ('crafted', 1.5, 1, 0.0, 'crafting_shapeless: tannin, leathers'),
    "treated_wood": ('crafted', 1.0, 1, 0.0, 'crafting_shaped: treated_wood'),
    "troll_leather": ('mob', 'overworld', 1, 0.5, 'trolls'),
    "troll_tusk": ('mob', 'overworld', 1, 0.5, 'trolls'),
    "twilight_crystal": ('crafted', 1.75, 1, 0.5, 'amber and a diamond at the arcane workbench, after research (Thaumic Twilight)'),
    "twisting_vines": ('ore', ('nether', 'common'), 1, 0.0, 'warped forests'),
    "twistytwig": ('crafted', 2.0, 1, 0.0, 'wigglewood (Undergarden)'),
    "typhonite_spike": ('ore', ("antarchy", 'uncommon'), 1, 0.25, 'typhonite spikes in Antarchy\'s Thoraxis'),
    "umbral_spirit": ('mob', 'overworld', 1, 1.0, 'rare late Malum spirit'),
    "vengeance_essence": ('mob', 'overworld', 1, 0.25, 'vengeance spirits'),
    "vitium_vis_crystal": ('ore', ('overworld', 'uncommon'), 1, 0.5, 'vitium crystals from tainted land, or infused'),
    "void_core": ('mob', 'end', 1, 0.0, 'ender golems'),
    "void_jaw": ('mob', 'end', 1, 0.0, 'endermapteras'),
    "void_worm": ('boss', ('end', 2, 'void_worm'), 1, 0.0, 'dropped by void_worm'),
    "void_worm_eye": ('boss', ('end', 2, 'void_worm'), 1, 0.0, 'dropped by void_worm'),
    "warden_carapace": ('boss', ('overworld', 2, 'Warden'), 1, 0.0, 'the Warden (Deeper and Darker temples)'),
    "warden_tendril": ('boss', ('overworld', 2, 'Warden'), 1, 0.0, 'the Warden'),
    "water_essence": ('crafted', 1.5, 1, 0.0, 'imbuement: gems/source, water_bucket, snow_block, kelp'),
    "weeping_vines": ('ore', ('nether', 'common'), 1, 0.0, 'crimson forests'),
    "werewolf_bone": ('mob', 'overworld', 1, 0.0, 'dropped by werewolf'),
    "werewolf_fur": ('mob', 'overworld', 1, 0.0, 'dropped by werewolf'),
    "whale_tooth": ('mob', 'overworld', 1, 0.25, 'cachalot whales'),
    "whispering_death_scale": ('mob', 'overworld', 1, 0.0, 'dropped by whispering_death'),
    "whole_tarantula_hawk_wing": ('crafted', 3.0, 1, 0.0, 'crafting_shaped: tarantula_hawk_wing_fragment'),
    "wicked_spirit": ('mob', 'overworld', 1, 0.25, 'spirits harvested from slain mobs (Malum scythe)'),
    "wicked_weave": ('crafted', 2.0, 1, 0.0, 'worktable: white_wool, shadow_gem, unholy_symbol, dyes/blue'),
    "wild_vines": ('ore', ('overworld', 'common'), 1, 0.0, 'jungles'),
    "wilden_horn": ('mob', 'overworld', 1, 0.0, 'dropped by wilden_hunter'),
    "wilden_wing": ('mob', 'overworld', 1, 0.0, 'dropped by wilden_stalker'),
    "witherbone": ('mob', 'nether', 1, 0.0, 'wither skeletons'),
    "withering_soul": ('boss', ('nether', 2, 'Wither'), 1, 0.0, 'the Wither'),
    "witherite": ('boss', ('overworld', 2, 'Harbinger'), 1, 0.0, 'the Harbinger'),
    "worm_tooth": ('mob', "antarchy", 1, 0.0, 'dropped by worm'),
    "xpetrified_orb": ('crafted', 2.5, 1, 0.5, 'the black hole turns experience into orbs (Forbidden Arcanus)'),
    "zeith_fur": ('crafted', 2.25, 1, 0.5, 'white wool, amber and lapis on the infusion altar, after research (Thaumic Additions)'),
}
FROM.update({
    "gelum_gem": ['arctic_fur', 'crepusculum_shard'],
    "ignis_gem": ['fiery_blood', 'furious_pearl'],
    "big_snail_shell": ['snail_shell'],
    "canvas": ['straw'],
    "crystallized_blood": ['rotten_flesh'],
    "photovoltaic_cell": ['basic_photovoltaic_cell'],
    "elite_photovoltaic_cell": ['photovoltaic_cell'],
    "disjunction_cloth": ['thaumic_fabric'],
    "abjuration_essence": ['source_gem'],
    "adaminite_fabric": ['adaminite'],
    "aerial_pearl": ['ender_pearl'],
    "aerial_spirit": ['paltaeria'],
    "air_essence": ['source_gem', 'wilden_wing'],
    "aqueous_spirit": ['mermaids_gem'],
    "ashen_fabric": ['ash', 'dawnstone'],
    "atomic_alloy": ['reinforced_alloy'],
    "bison_fur": ['bison_fur_strand'],
    "blank_thread": ['magebloom_fiber'],
    "bone_handle": ['dark_rod'],
    "bone_heart": ['fused_bone'],
    "celestial_pearl": ['ender_pearl', 'ichor'],
    "conjuration_essence": ['source_gem', 'wilden_horn'],
    "copper_line": ['fishing_line'],
    "crepusculum_shard": ['primordial_pearl'],
    "crimson_eye": ['crimson_alloy'],
    "dark_metal_plate": ['dark_metal', 'monster_skin'],
    "dark_spike": ['dark_gem'],
    "dark_stick": ['dark_gem'],
    "diamond_hook": ['iron_hook'],
    "diamond_line": ['fishing_line'],
    "dragon_horn": ['dragonbone'],
    "dragon_soul_crystal": ['blue_geode'],
    "dreamwood_twig": ['livingwood_twig'],
    "earth_essence": ['source_gem'],
    "enchanted_fabric": ['enchanted_string', 'thaumic_fabric', 'thaumium'],
    "endest_pearl": ['neutronium'],
    "final_star_shard": ['nether_star'],
    "fire_essence": ['source_gem'],
    "fireproof_scalemail": ['deadly_nadder_scale', 'gronckle_scale', 'hideous_zippleback_scale', 'hobgobbler_scale', 'monstrous_nightmare_scale', 'night_fury_scale', 'skrill_scale', 'speed_stinger_scale', 'terrible_terror_scale', 'whispering_death_scale'],
    "fluix_pearl": ['fluix'],
    "gold_hook": ['iron_hook'],
    "golden_line": ['fishing_line'],
    "great_naga_scale": ['naga_scale'],
    "heavy_hook": ['iron_hook'],
    "hemp_fabric": ['hemp_fiber', 'treated_wood'],
    "ichor_cloth": ['ichor', 'thaumic_fabric'],
    "ichorcloth_rod": ['ichor', 'ichor_cloth'],
    "inflictor_gem": ['dawnstone'],
    "iron_line": ['fishing_line'],
    "lesser_soul_gem": ['soul_shard'],
    "lucid_pearl": ['ender_pearl'],
    "magic_cloth": ['arcane_essence'],
    "mana_pearl": ['ender_pearl'],
    "manaweave_cloth": ['mana_string'],
    "manipulation_essence": ['source_gem'],
    "mithminite_fabric": ['mithminite'],
    "mithminite_handle": ['mithminite'],
    "mithril_weave": ['chains', 'mithril'],
    "moon_stone": ['unstable_ingot'],
    "nether_star_hook": ['diamond_hook', 'nether_star'],
    "overcharged_crystal": ['fluxite'],
    "pewter_inlay": ['pewter'],
    "pixie_dust": ['mana_pearl'],
    "red_string": ['pixie_dust'],
    "redstone_hook": ['iron_hook'],
    "reinforced_alloy": ['infused_alloy'],
    "reinforced_echo_shard": ['echo_shard', 'warden_carapace'],
    "soulwoven_silk": ['aerial_spirit'],
    "spell_cloth": ['mana_pearl', 'manaweave_cloth'],
    "spiked_turtle_shell": ['spiked_scute'],
    "spikey_claws": ['dark_spike'],
    "tanned_leather": ['treated_leather'],
    "teleportation_core": ['atomic_alloy'],
    "water_essence": ['source_gem'],
    "whole_tarantula_hawk_wing": ['tarantula_hawk_wing'],
    "wicked_weave": ['shadow_gem'],
})
DANGER.update({
    "utherium": (0.25, "the Depths, which the Undergarden marks as lethal: utheric clusters grow only there"),
    "imbued_bones": (0.25, 'the catacombs'),
    "typhonite_spike": (0.25, 'Thoraxis'),
    "amethyst_crab_shell": (0.25, 'the amethyst nest'),
    "amphithere_feather": (0.25, 'amphitheres'),
    "armor_shard": (0.25, 'the Knight stronghold'),
    "borer_essence": (0.25, 'the Dark Tower'),
    "centipede_leg": (0.25, 'deep caves'),
    "chitin_claw": (0.25, 'clawdians'),
    "cockatrice_eye": (0.25, 'cockatrices'),
    "crocodile": (0.25, 'crocodiles'),
    "crystallized_coral": (0.25, 'coral golems'),
    "deadly_nadder_scale": (0.5, 'a Book of Dragons dragon'),
    "deathworm_chitin": (0.25, 'death worms'),
    "drake_backplate": (0.25, 'drakes'),
    "dread_shard": (0.25, 'mausoleums'),
    "dropbear_claw": (0.25, 'dropbears'),
    "dying_ember": (0.25, 'ignited berserkers'),
    "echo_shard": (0.25, 'the deep dark'),
    "elastic_tendon": (0.25, 'murmurs'),
    "emperors_cloth": (0.25, 'hedge mazes'),
    "fish_bones": (0.25, 'skelewags'),
    "gronckle_scale": (0.5, 'a Book of Dragons dragon'),
    "hideous_zippleback_scale": (0.5, 'a Book of Dragons dragon'),
    "hippogryph_talon": (0.25, 'hippogryphs'),
    "infernal_ember": (0.25, 'Lord Pumpkinhead'),
    "koboleton_bone": (0.25, 'the Cursed Pyramid'),
    "lacrima": (0.25, 'the acropolis'),
    "lionfish_spike": (0.25, 'the sunken city'),
    "manticore_wing": (0.25, 'manticores'),
    "maze_slime": (0.25, 'the labyrinth'),
    "monstrous_nightmare_scale": (0.5, 'a Book of Dragons dragon'),
    "night_fury_scale": (0.75, 'a Book of Dragons dragon'),
    "light_fury_scale": (0.75, 'a Book of Dragons dragon'),
    "nightmare_claw": (0.25, 'nightmare stalkers'),
    "nightmare_scale": (0.25, 'nightmares'),
    "red_thread": (0.25, 'the labyrinth'),
    
    
    "serpent_tooth": (0.25, 'lava'),
    "siren_tear": (0.25, 'sirens'),
    "skrill_scale": (0.5, 'a Book of Dragons dragon'),
    
    "speed_stinger_scale": (0.25, 'a Book of Dragons dragon'),
    "stymphalian_feather": (0.25, 'stymphalian birds'),
    "thrasher_tooth": (0.25, 'deep ocean'),
    "werewolf_bone": (0.25, 'werewolves'),
    "werewolf_fur": (0.25, 'werewolves'),
    "whispering_death_scale": (0.5, 'a Book of Dragons dragon'),
})
TIME.update({
    "essence_of_the_bees": (0.25, 'a long quest line'),
    "storm_stone": (0.25, 'only in thunderstorms'),
    "dream_crystal": (0.5, 'one dream shard a night'),
    "star_fragment": (0.25, 'shooting stars only at night'),
    "sun_crystal": (0.25, 'charging in sunlight'),
})

# 0.38: the eighteen new mods (tools/compat_038.py)
for _table, _new in ((METALS, _c38.DIFF_METALS), (GEMS, _c38.DIFF_GEMS), (PARTS, _c38.DIFF_PARTS)):
    assert not set(_table) & set(_new), set(_table) & set(_new)
    _table.update(_new)
DIM.update(_c38.DIM)
assert not set(FROM) & set(_c38.DIFF_FROM)
FROM.update(_c38.DIFF_FROM)
DIM_DANGER.update(_c38.DIM_DANGER)
TIME.update(_c38.TIME)
DANGER.update(_c38.DANGER)
# 0.39: the twenty new mods (tools/compat_039.py)
for _table, _new in ((METALS, _c39.DIFF_METALS), (GEMS, _c39.DIFF_GEMS), (PARTS, _c39.DIFF_PARTS)):
    assert not set(_table) & set(_new), set(_table) & set(_new)
    _table.update(_new)
DIM.update(_c39.DIM)
assert not set(FROM) & set(_c39.DIFF_FROM)
FROM.update(_c39.DIFF_FROM)
DIM_DANGER.update(_c39.DIM_DANGER)
TIME.update(_c39.TIME)
DANGER.update(_c39.DANGER)


import source_rarity as _sr  # noqa: E402


def difficulty(mid, _seen=None):
    """1..5, or None for a material not listed."""
    entry = METALS.get(mid) or GEMS.get(mid) or CLOTH.get(mid) or PARTS.get(mid)
    if entry is None:
        return None
    source, detail, depth, gate, _note = entry
    # measured from the mods' jars where there is data (tools/source_rarity.py): an ore's real rarity in place of its
    # label, a mob drop's chance and its mob's spawns, a boss drop's amount per kill
    if source == "ore":
        measured = _sr.ore_base(mid, detail[0], ORE[detail[1]])
        base = (ORE[detail[1]] if measured is None else measured) + DIM[detail[0]] + DIM_DANGER.get(detail[0], 0.0)
    elif source in ("mob", "chest"):
        base = (2.0 if source == "mob" else 2.5) + DIM[detail] + DIM_DANGER.get(detail, 0.0)
        if source == "mob":
            base += _sr.mob_adjust(mid) or 0.0
    elif source == "boss":
        base = BOSS[detail[1]] + (_sr.boss_adjust(mid) or 0.0)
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


# Our traits are priced by what they do (tools/trait_power.py), at POINTS_PER_UNIT points to one unit of TRAIT_VALUE.
# At 2 points a unit the median trait (6 points at level 2) counts the 1.5 a level every one of ours used to, so the
# switch only redistributes: a strong trait counts more than before and a weak one less. Set bonuses, Unbreakable and
# Soulbound keep the table's price.
POINTS_PER_UNIT = 2.0
_OUR_TRAITS = None


def _our_traits():
    global _OUR_TRAITS
    if _OUR_TRAITS is None:
        try:
            import trait_power
            _OUR_TRAITS = trait_power.load_traits()
        except Exception:
            _OUR_TRAITS = {}
    return _OUR_TRAITS


def trait_value(traits):
    """traits: the head's [{"trait": id, "level": n}] -> total value."""
    import trait_power
    total = 0.0
    ours = _our_traits()
    for t in traits:
        ns, _, path = t["trait"].rpartition(":")
        level = t.get("level", 1)
        if (ns == "silentcrossroads" and path in ours and not path.startswith("set_")
                and path not in ("unbreakable", "soulbound")):
            total += trait_power.power(ours[path], level) / POINTS_PER_UNIT
        else:
            total += TRAIT_VALUE.get(path, 1.5) * level
    return total


# ---------------------------------------------------------------- alloys
# A Crossroads alloy is scored like a crafted metal: it starts from the hardest thing that goes into it (its hardest
# metal, or the catalyst when that is harder: a nether star, a beacon, dragon's breath...), then a quarter point for the
# alloying itself and an eighth for each metal past two (more mods' metals to gather). Its stats then come from that
# difficulty like any other metal's (alloys.py --restat).
ALLOY_STEP = 0.25
ALLOY_EXTRA_METAL = 0.125
EXTERNAL_METALS = {  # Silent Gear's own metals that alloys use (alloy_defs.EXTERNAL)
    "steel": 1.5,              # iron in a blast furnace, or another mod's steel
    "brass": 1.25,             # Create: copper and zinc
    "osmium": 1.5,             # Mekanism ore
    "electrum": 1.5,           # gold and silver
    "refined_obsidian": 2.75,  # Mekanism: obsidian dust and a diamond in the infuser, then the compressor
    "refined_glowstone": 2.25, # Mekanism: glowstone in the compressor
}
CATALYST = {  # vanilla catalysts (a scored material's own difficulty is used where there is one)
    "minecraft:beacon": 3.75, "minecraft:dragon_breath": 3.0, "minecraft:end_crystal": 2.75,
    "minecraft:heavy_core": 3.0, "minecraft:enchanted_golden_apple": 3.0, "minecraft:totem_of_undying": 2.5,
    "minecraft:wither_skeleton_skull": 2.5, "minecraft:wither_rose": 3.75, "minecraft:sculk_catalyst": 2.5,
    "minecraft:chorus_fruit": 2.5, "minecraft:popped_chorus_fruit": 2.5, "minecraft:netherite_scrap": 2.5,
    "minecraft:ghast_tear": 2.0, "minecraft:blaze_rod": 2.0, "minecraft:blaze_powder": 2.0, "minecraft:fire_charge": 2.0,
    "minecraft:ender_eye": 2.0, "minecraft:prismarine_crystals": 2.0, "minecraft:golden_apple": 1.5,
    "minecraft:phantom_membrane": 1.5, "minecraft:rabbit_foot": 1.5, "minecraft:diamond": 1.5,
    "minecraft:emerald": 1.5, "minecraft:emerald_block": 1.75, "minecraft:amethyst_shard": 1.5,
    "minecraft:blue_ice": 1.5, "minecraft:crying_obsidian": 1.5, "minecraft:tinted_glass": 1.5,
    "minecraft:glowstone_dust": 1.5, "minecraft:spyglass": 1.5, "minecraft:comparator": 1.25, "minecraft:quartz": 1.25,
    "minecraft:soul_sand": 1.25, "minecraft:soul_soil": 1.25, "minecraft:soul_torch": 1.25,
    "minecraft:soul_lantern": 1.25, "minecraft:magma_block": 1.25, "minecraft:packed_ice": 1.25,
    "minecraft:glow_ink_sac": 1.25, "minecraft:glow_berries": 1.25, "minecraft:flowering_azalea": 1.25,
    "minecraft:slime_ball": 1.25, "minecraft:slime_block": 1.25,
}


def catalyst_difficulty(item):
    mid = item.split(":", 1)[1]
    if item in CATALYST:
        return CATALYST[item]
    if mid in PARTS or mid in METALS or mid in GEMS:
        return difficulty(mid)
    return 1.0


def alloy_difficulty(alloy):
    """An alloy's difficulty from its metals and catalyst (see above)."""
    metals = [EXTERNAL_METALS.get(p) or difficulty(p) for p in alloy.parents]
    start = max(max(metals), catalyst_difficulty(alloy.catalyst))
    return min(5.0, start + ALLOY_STEP + ALLOY_EXTRA_METAL * (len(alloy.parents) - 2))
