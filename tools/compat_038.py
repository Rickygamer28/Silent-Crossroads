"""0.38: thirteen new mods. Batch A: Galosphere, Deep Aether, Auroral, Nature's Aura and Neo Vitae.

Item ids, tags, recipes, loot and colours come from the mods' jars (the "silent foundry test" pack, 2026-12). Every
material only loads where its mod is installed: metals and gems go through a c: tag (filled here when the mod
doesn't tag its own item), parts list the mod's item ids.

Everything about these mods lives here and the other tools merge it in: group5.py (metals and gems), compat_035.py
(parts and main-material trait sets), metal_difficulty.py (where each comes from), traits.py (new traits and who gets
which), mod_names.py, bonuses.py (set themes) and difficulty_info.py (dimension names).
"""

GAL, DA, AUR, NA, NV = "galosphere", "deep_aether", "auroral", "naturesaura", "neovitae"


# ---------------------------------------------------------------------------------------------- metals and gems
def mains(metal, gem, T, GEM_TAGS):
    """Called from group5.add with its metal()/gem() helpers (same arguments)."""
    # Galosphere: palladium (its silver, renamed in 1.5) from small and large Overworld ores; allurite and lumiere
    # crystals from the Crystal Canyons
    metal("palladium", "Palladium", GAL, 0xFF8A979E, "iron", 650, 2.5, 8.0, 15, 0.5, 22, 40,
          T(("silentgear:malleable", 1), ("silentgear:lustrous", 1)), 1050,
          nugget=f"{GAL}:palladium_nugget", block=f"{GAL}:palladium_block", raw=f"{GAL}:raw_palladium")
    gem("allurite", "Allurite", GAL, 0xFF2EA1A0, "iron", 450, 2.5, 8.0, 14, 0.5, 20, 40,
        T(("silentgear:refractive", 1), ("silentgear:lustrous", 1)), [f"{GAL}:allurite_shard"])
    gem("lumiere", "Lumiere", GAL, 0xFFD8913E, "iron", 450, 2.5, 8.0, 14, 0.5, 20, 40,
        T(("silentgear:refractive", 1), ("silentgear:lustrous", 1)), [f"{GAL}:lumiere_shard"])

    # Deep Aether: skyjade, an Aether ore whose own tools are strongest new (Zanite's opposite); stratus, crafted from
    # chromatic aerclouds, a step past gravitite
    gem("skyjade", "Skyjade", DA, 0xFF7AA059, "iron", 550, 2.5, 7.5, 15, 0.5, 18, 40,
        T(("silentgear:lustrous", 1), ("silentgear:light", 1)), [f"{DA}:skyjade"])
    metal("stratus", "Stratus", DA, 0xFFD3A2D3, "diamond", 1450, 4.0, 9.5, 20, 2.5, 16, 60,
          T(("silentgear:light", 2), ("silentgear:stellar", 1)), 1300, ingot=f"{DA}:stratus_ingot",
          block=f"{DA}:stratus_block")

    # Auroral: shimmersteel, iron, copper and coal infused with liquid aura in a glacial basin during an aurora;
    # aurora shards from frozen petals the same way
    metal("shimmersteel", "Shimmersteel", AUR, 0xFF35AAF1, "iron", 850, 3.0, 8.5, 16, 1.0, 22, 45,
          T(("silentgear:chilled", 1), ("silentgear:lustrous", 1)), 1150, ingot=f"{AUR}:shimmersteel_ingot")
    gem("aurora_shard", "Aurora Shard", AUR, 0xFFA974E4, "iron", 500, 2.5, 8.0, 14, 0.5, 24, 45,
        T(("silentgear:stellar", 1), ("silentgear:refractive", 1)), [f"{AUR}:aurora_shard"])

    # Nature's Aura: iron and gold changed on the Natural Altar, the Offering Table's Ingot of the Skies and the
    # Ingot of the Depths made from it with netherite scrap
    metal("infused_iron", "Infused Iron", NA, 0xFF2EA436, "iron", 700, 2.5, 7.5, 16, 0.5, 18, 40,
          T(("silentgear:organic", 1), ("silentgear:renew", 1)), 1100, ingot=f"{NA}:infused_iron",
          block=f"{NA}:infused_iron_block")
    metal("tainted_gold", "Tainted Gold", NA, 0xFFA86022, "stone", 250, 2.0, 11.0, 11, 0.0, 26, 35,
          T(("silentgear:soft", 1), ("silentgear:cursed", 1)), 900, ingot=f"{NA}:tainted_gold",
          block=f"{NA}:tainted_gold_block")
    metal("sky_ingot", "Ingot of the Skies", NA, 0xFF86D7FC, "diamond", 1500, 4.0, 10.0, 20, 2.5, 22, 60,
          T(("silentgear:light", 2), ("silentgear:stellar", 1)), 1350, ingot=f"{NA}:sky_ingot",
          block=f"{NA}:sky_ingot_block")
    metal("depth_ingot", "Ingot of the Depths", NA, 0xFF564360, "netherite", 2200, 5.5, 10.5, 22, 3.5, 18, 70,
          T(("silentgear:hard", 2), ("silentgear:fireproof", 1)), 1550, ingot=f"{NA}:depth_ingot",
          block=f"{NA}:depth_ingot_block")

    # Neo Vitae: demonite from the demons of its dungeon dimension, smelted to hellforged ingots (tagged by the mod)
    metal("hellforged", "Hellforged", NV, 0xFF80C2C6, "diamond", 1400, 4.5, 9.0, 20, 2.0, 18, 60,
          T(("silentgear:jagged", 1), ("silentgear:hard", 1)), 1400, block=f"{NV}:hellforged_block",
          raw=f"{NV}:raw_demonite")


# main materials and their trait lists ("sc:" are Silent Crossroads traits)
MAIN_SETS = [
    ("palladium", {"main": ["malleable", "lustrous", "sc:undead_bane", "sc:unyielding"]}),
    ("allurite", {"main": ["refractive", "lustrous", "sc:farsight"], "setting": ["sc:farsight", "lucky"]}),
    ("lumiere", {"main": ["refractive", "lustrous", "sc:lumiere_glow"], "setting": ["sc:lumiere_glow", "lucky"]}),
    ("skyjade", {"main": ["lustrous", "light", "sc:skyjade_edge"], "setting": ["sc:sky_walker", "light"]}),
    ("stratus", {"main": ["light", "stellar", "sc:stratus_glide", "sc:sky_walker"]}),
    ("shimmersteel", {"main": ["chilled", "lustrous", "sc:aurora_mend", "sc:frostproof"]}),
    ("aurora_shard", {"main": ["stellar", "refractive", "sc:aurora_mend"], "setting": ["sc:starlit", "chilled"]}),
    ("infused_iron", {"main": ["organic", "renew", "sc:aura_bloom"]}),
    ("tainted_gold", {"main": ["soft", "cursed", "sc:aura_bloom"]}),
    ("sky_ingot", {"main": ["light", "stellar", "sc:aura_bloom", "sc:sky_walker"]}),
    ("depth_ingot", {"main": ["hard", "fireproof", "sc:aura_bloom", "sc:dense"]}),
    ("hellforged", {"main": ["jagged", "hard", "sc:life_tithe", "sc:soul_leech"]}),
]


# ---------------------------------------------------------------------------------------------- parts
# id: (name, color, categories, items, stage, {part: [traits]}), like compat_036.P
P = {
    # ---- Galosphere
    "pink_salt": ("Pink Salt Shard", 0xFFE59684, ["gem", "basic"], [f"{GAL}:pink_salt_shard"], "E",
                  {"tip": ["sharp", "chipping"]}),
    # ---- Auroral: woven leather and wool infused into shimmerweave
    "shimmerweave": ("Shimmerweave Fabric", 0xFF19B3D9, ["cloth", "intermediate"], [f"{AUR}:shimmerweave_fabric"], "M",
                     {"lining": ["sc:frostproof", "flexible"], "grip": ["flexible", "chilled"]}),
    # ---- Nature's Aura
    "gold_leaf": ("Gold Leaf", 0xFFCAB926, ["organic", "basic"], [f"{NA}:gold_leaf"], "E",
                  {"binding": ["organic", "brilliant"]}),
    "brilliant_fiber": ("Brilliant Fiber", 0xFFACACAC, ["fiber", "intermediate"], [f"{NA}:gold_fiber"], "M",
                        {"cord": [], "binding": ["flexible", "brilliant"]}),
    "ancient_rod": ("Ancient Wood Rod", 0xFF60314A, ["wood", "intermediate"], [f"{NA}:ancient_stick"], "M",
                    {"rod": ["sc:aura_bloom", "flexible"]}),
    # ---- Neo Vitae: what its demons drop, and what the altar and arrays make of it
    "gore_clotted_fang": ("Gore-Clotted Fang", 0xFF9E6158, ["organic", "advanced"], [f"{NV}:gore_clotted_fang"], "M",
                          {"tip": ["jagged", "sc:serrated"]}),
    "frozen_marrow": ("Frozen Marrow Shard", 0xFF4983AE, ["organic", "advanced"], [f"{NV}:frozen_marrow_shard"], "M",
                      {"tip": ["chilled", "sc:crippling"]}),
    "cinder_heart": ("Cinder Heart Fragment", 0xFF94192A, ["organic", "advanced"], [f"{NV}:cinder_heart_fragment"], "M",
                     {"setting": ["fiery", "mighty"]}),
    "permafrost_core": ("Permafrost Core", 0xFF6BA2C7, ["gem", "advanced"], [f"{NV}:permafrost_core"], "L",
                        {"setting": ["chilled", "sc:ward_shell"]}),
    "blight_marrow": ("Blight Marrow", 0xFF4B336D, ["organic", "advanced"], [f"{NV}:blight_marrow"], "M",
                      {"rod": ["cursed", "flexible"]}),
    "revenant_plate": ("Revenant Plate", 0xFF444148, ["metal", "advanced"], [f"{NV}:revenant_plate"], "L",
                       {"coating": ["hard", "sc:life_tithe", "sc:dread"]}),
    "sentient_plate": ("Sentient Plate", 0xFF57AEB3, ["metal", "advanced"], [f"{NV}:sentient_plate"], "M",
                       {"coating": ["sturdy", "sc:soul_leech"]}),
    "prismatic_spiritus": ("Prismatic Spiritus Gem", 0xFF6E7DA5, ["gem", "advanced"], [f"{NV}:prismatic_spiritus_gem"],
                           "L", {"setting": ["lucky", "lustrous"]}),
}
EXTRA_ITEMS = {}


# ---------------------------------------------------------------------------------------------- difficulty
# id: (source, details, depth, gate, note), as in metal_difficulty.METALS
DIFF_METALS = {
    "palladium": ("ore", ("overworld", "uncommon"), 1, 0.0, "small and large Overworld ores (Galosphere)"),
    "stratus": ("crafted", 2.5, 2, 0.0, "chromatic aerclouds (sterling aerclouds enchanted) in the Aether"),
    "shimmersteel": ("crafted", 1.0, 2, 0.25, "iron, copper and coal infused with liquid aura in a glacial basin "
                                              "under an aurora (cold biomes, open sky)"),
    "infused_iron": ("crafted", 1.0, 1, 0.5, "iron on the Natural Altar, which needs a Ritual of the Forest and aura"),
    "tainted_gold": ("crafted", 1.0, 1, 0.5, "gold on the Natural Altar"),
    "sky_ingot": ("crafted", 1.75, 1, 0.5, "infused iron or tainted gold offered to the gods on the Offering Table "
                                           "(a Calling Spirit)"),
    "depth_ingot": ("crafted", 2.5, 1, 0.0, "ingots of the skies with netherite scrap and gold"),
    "hellforged": ("mob", "vitae", 1, 0.0, "raw demonite from the demons of Neo Vitae's dungeons, also in their chests"),
}
DIFF_GEMS = {
    "allurite": ("ore", ("overworld", "uncommon"), 1, 0.0, "crystal clusters in Galosphere's Crystal Canyons"),
    "lumiere": ("ore", ("overworld", "uncommon"), 1, 0.0, "crystal clusters in Galosphere's Crystal Canyons"),
    "skyjade": ("ore", ("aether", "common"), 1, 0.0, "Aether ore in holystone (Deep Aether)"),
    "aurora_shard": ("crafted", 1.0, 2, 0.25, "frozen petals from aurora blooms, infused in a glacial basin"),
}
DIFF_PARTS = {
    "pink_salt": ("ore", ("overworld", "common"), 1, 0.0, "pink salt in Galosphere's caves"),
    "shimmerweave": ("crafted", 1.0, 2, 0.25, "leather and wool infused in a glacial basin under an aurora"),
    "gold_leaf": ("crafted", 1.0, 1, 0.25, "gold and leaves (Nature's Aura)"),
    "brilliant_fiber": ("crafted", 1.0, 1, 0.25, "gold nuggets, grass and leaves"),
    "ancient_rod": ("crafted", 1.0, 2, 0.5, "ancient wood from the Ritual of the Forest"),
    "gore_clotted_fang": ("mob", "vitae", 1, 0.0, "demons of Neo Vitae's dungeons"),
    "frozen_marrow": ("mob", "vitae", 1, 0.0, "frost demons of Neo Vitae's dungeons"),
    "cinder_heart": ("mob", "vitae", 1, 0.0, "fire demons of Neo Vitae's dungeons"),
    "permafrost_core": ("mob", "vitae", 1, 0.5, "the glacial demon of Neo Vitae's dungeons"),
    "blight_marrow": ("mob", "vitae", 1, 0.0, "corrosive demons of Neo Vitae's dungeons"),
    "revenant_plate": ("crafted", 2.75, 2, 0.5, "a gore-clotted fang on a tier 3 blood altar"),
    "sentient_plate": ("crafted", 1.0, 2, 0.5, "an iron chestplate bound in an alchemy array"),
    "prismatic_spiritus": ("crafted", 2.75, 2, 0.5, "spiritus crystals refined (Neo Vitae)"),
}
DIFF_MOD_ORDER = {
    "galosphere": [["palladium", "allurite", "lumiere"]],
    "deep_aether": [["skyjade"], ["stratus"]],
    "naturesaura": [["infused_iron", "tainted_gold"], ["sky_ingot"], ["depth_ingot"]],
}
# Neo Vitae's dungeons: entered through its own portal once its altar is going (a mod's mid-game), and full of demons
DIM = {"vitae": 1.0}
DIM_DANGER = {"vitae": 0.25}
DIM_NAMES = {"vitae": "Neo Vitae's dungeons"}
TIME = {"shimmersteel": (0.25, "auroras come every few nights"), "aurora_shard": (0.25, "auroras come every few nights")}
DANGER = {}


# ---------------------------------------------------------------------------------------------- the rest
MOD_NAMES = {GAL: "Galosphere", DA: "Deep Aether", AUR: "Auroral", NA: "Nature's Aura", NV: "Neo Vitae"}
SECTIONS = {"Magic mods": {NA, NV}, "Adventure and boss mods": {GAL, DA, AUR}}
SET_THEME = {"stratus": "sky", "sky_ingot": "sky", "depth_ingot": "shadow", "hellforged": "blood",
             "shimmersteel": "frost", "aurora_shard": "star"}


def define_traits(trait, hook, reveal, crepair, ceffect, TOOL):
    """New traits, defined with traits.py's helpers."""
    trait("lumiere_glow", "Lumiere Glow", "In the dark, mobs nearby glow (6 blocks per level)", [reveal(6, "dark")])
    trait("skyjade_edge", "Skyjade Edge", "Like Deep Aether skyjade tools: the newer it is, the more damage and "
          "mining speed it has (up to +15% per level at full durability)", [hook("skyjade", value=0.15)],
          conditions=TOOL)
    trait("stratus_glide", "Stratus Glide", "Slow falling while falling", [ceffect("minecraft:slow_falling", "falling")])
    trait("aurora_mend", "Aurora Mend", "Repairs at night under the open sky", [crepair(30, "open_sky_night")])
    trait("aura_bloom", "Aura Bloom", "Repairs by drawing Aura from the area (Nature's Aura): 2 durability per "
          "level every 6 seconds", [hook("natures_aura", value=2, cost=500, interval=6)])
    trait("life_tithe", "Life Tithe", "Each hit costs half a heart for 12% more damage per level, while you're above "
          "half health", [hook("life_tithe", value=0.12, amount=1.0)], conditions=TOOL)


def gives(give):
    """Who gets which trait beyond the trait sets above (the mechanic of each mod is in its sets)."""
