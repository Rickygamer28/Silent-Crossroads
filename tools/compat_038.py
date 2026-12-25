"""0.38: eighteen new mods. Batch A: Galosphere, Deep Aether, Auroral, Nature's Aura and Neo Vitae. Batch B: Create: New
Age, Create Big Cannons, AdvancedAE and ExtendedAE. Batch C: Modern Industrialization, Extreme Reactors and Bigger Reactors
Rework. Apotheosis: its two missing salvage materials, traits on its stats, Champion's Bane and Capturing. Shadered+:
the star forge's two alloys and the sky crystal. Batch D: Eternal Starlight, Ad Astra, PneumaticCraft, Integrated
Dynamics and Enigmatic Legacy Plus.

Item ids, tags, recipes, loot and colours come from the mods' jars (the "silent foundry test" pack, 2026-12). Every
material only loads where its mod is installed: metals and gems go through a c: tag (filled here when the mod
doesn't tag its own item), parts list the mod's item ids.

Everything about these mods lives here and the other tools merge it in: group5.py (metals and gems), compat_035.py
(parts and main-material trait sets), metal_difficulty.py (where each comes from), traits.py (new traits and who gets
which), mod_names.py, bonuses.py (set themes) and difficulty_info.py (dimension names).
"""

GAL, DA, AUR, NA, NV = "galosphere", "deep_aether", "auroral", "naturesaura", "neovitae"
CNA, CBC, AAE, EAE = "create_new_age", "createbigcannons", "advanced_ae", "extendedae"
MI, ER, BRR = "modern_industrialization", "bigreactors", "biggerreactorsrework"
SKY = "skyblocks"  # Shadered+ (an add-on for Shadered)
ES, AA_, PNC, IDY, ELP = "eternal_starlight", "ad_astra", "pneumaticcraft", "integrateddynamics", "enigmaticlegacyplus"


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
    metal("depth_ingot", "Ingot of the Depths", NA, 0xFF6E5A80, "netherite", 2200, 5.5, 10.5, 22, 3.5, 18, 70,
          T(("silentgear:hard", 2), ("silentgear:fireproof", 1)), 1550, ingot=f"{NA}:depth_ingot",
          block=f"{NA}:depth_ingot_block")

    # Neo Vitae: demonite from the demons of its dungeon dimension, smelted to hellforged ingots (tagged by the mod)
    metal("hellforged", "Hellforged", NV, 0xFF80C2C6, "diamond", 1400, 4.5, 9.0, 20, 2.0, 18, 60,
          T(("silentgear:jagged", 1), ("silentgear:hard", 1)), 1400, block=f"{NV}:hellforged_block",
          raw=f"{NV}:raw_demonite")

    # ---------------------------------------------------------------- batch B
    # Create: New Age: iron, gold and diamond charged in its energiser (machine-made, no molten form)
    gem("overcharged_iron", "Overcharged Iron", CNA, 0xFF96B1AD, "iron", 700, 2.5, 8.0, 16, 0.5, 16, 40,
        T(("silentgear:malleable", 1), ("silentgear:accelerate", 1)), [f"{CNA}:overcharged_iron"],
        tag="c:ingots/overcharged_iron", cats=("metal",))
    gem("overcharged_gold", "Overcharged Gold", CNA, 0xFFEBC035, "stone", 300, 2.0, 12.0, 12, 0.0, 26, 40,
        T(("silentgear:soft", 1), ("silentgear:accelerate", 1)), [f"{CNA}:overcharged_gold"],
        tag="c:ingots/overcharged_gold", cats=("metal",))
    gem("overcharged_diamond", "Overcharged Diamond", CNA, 0xFF49CCC1, "diamond", 1700, 4.0, 9.5, 20, 2.5, 14, 60,
        T(("silentgear:lustrous", 1), ("silentgear:accelerate", 1)), [f"{CNA}:overcharged_diamond"])
    # Create Big Cannons: cast iron (iron and coal compacted in a heated basin) and nethersteel (netherite scrap and
    # cast iron or steel, superheated); both tagged by the mod
    metal("cast_iron", "Cast Iron", CBC, 0xFF6A6A72, "iron", 600, 3.0, 6.5, 16, 1.0, 10, 35,
          T(("silentgear:heavy", 1), ("silentgear:brittle", 1)), 1150, nugget=f"{CBC}:cast_iron_nugget",
          block=f"{CBC}:cast_iron_block")
    metal("nethersteel", "Nethersteel", CBC, 0xFF6E6466, "netherite", 2100, 5.0, 9.5, 21, 3.5, 12, 65,
          T(("silentgear:hard", 2), ("silentgear:fireproof", 1)), 1550, nugget=f"{CBC}:nethersteel_nugget",
          block=f"{CBC}:nethersteel_block")
    # AdvancedAE: quantum alloy from its reaction chamber (copper, ender pearls, singularity dust in quantum infusion)
    gem("quantum_alloy", "Quantum Alloy", AAE, 0xFF9762CD, "netherite", 2000, 5.0, 11.0, 21, 3.0, 20, 70,
        T(("silentgear:light", 1), ("silentgear:accelerate", 2)), [f"{AAE}:quantum_alloy"],
        tag="c:ingots/quantum_alloy", cats=("metal",))
    # ExtendedAE: entro crystals (grown from entro seeds, made from fluix) and entro infused ingots (tagged by the mod)
    gem("entro_crystal", "Entro Crystal", EAE, 0xFF118F82, "diamond", 1000, 3.5, 9.5, 18, 1.5, 20, 55,
        T(("silentgear:refractive", 2), ("silentgear:lustrous", 1)), [], tag="c:gems/entro")
    gem("entro_ingot", "Entro Infused Ingot", EAE, 0xFF35BC8E, "diamond", 1300, 4.0, 10.0, 19, 2.0, 20, 60,
        T(("silentgear:malleable", 1), ("silentgear:refractive", 1)), [], tag="c:ingots/infused_entro",
        cats=("metal",))

    # ---------------------------------------------------------------- batch C
    # Modern Industrialization: its alloys (mixer dusts, then the blast furnace for the later ones) and tungsten ore;
    # all tagged by the mod
    metal("cupronickel", "Cupronickel", MI, 0xFFB36C4E, "iron", 500, 2.0, 8.0, 14, 0.5, 18, 35,
          T(("silentgear:malleable", 1), ("silentgear:aquatic", 1)), 1250, nugget=f"{MI}:cupronickel_nugget",
          block=f"{MI}:cupronickel_block")
    metal("battery_alloy", "Battery Alloy", MI, 0xFF7A607D, "iron", 450, 2.0, 7.5, 13, 0.0, 16, 35,
          T(("silentgear:soft", 1), ("silentgear:heavy", 1)), 600, nugget=f"{MI}:battery_alloy_nugget",
          block=f"{MI}:battery_alloy_block")
    metal("stainless_steel", "Stainless Steel", MI, 0xFFA1A8C2, "diamond", 1300, 3.5, 8.5, 19, 2.0, 14, 50,
          T(("silentgear:sturdy", 2), ("silentgear:malleable", 1)), 1500, nugget=f"{MI}:stainless_steel_nugget",
          block=f"{MI}:stainless_steel_block")
    metal("kanthal", "Kanthal", MI, 0xFFB69F18, "diamond", 1200, 3.5, 8.5, 18, 1.5, 14, 50,
          T(("silentgear:heat_resistant", 1), ("silentgear:fiery", 1)), 1500, nugget=f"{MI}:kanthal_nugget",
          block=f"{MI}:kanthal_block")
    metal("tungsten", "Tungsten", MI, 0xFF7B70AA, "diamond", 1700, 4.0, 7.0, 20, 2.5, 10, 55,
          T(("silentgear:heavy", 2), ("silentgear:hard", 1)), 1800, nugget=f"{MI}:tungsten_nugget",
          block=f"{MI}:tungsten_block", raw=f"{MI}:raw_tungsten")
    metal("superconductor", "Superconductor", MI, 0xFF5BC8DA, "netherite", 2000, 4.5, 11.0, 21, 3.0, 20, 70,
          T(("silentgear:accelerate", 2), ("silentgear:light", 1)), 1700, nugget=f"{MI}:superconductor_nugget")

    # Extreme Reactors (bigreactors) and Bigger Reactors Rework: yellorite ore, the reactor's waste and what the
    # reprocessor makes of it. Both mods share the c: tags; Bigger Reactors' blutonium isn't tagged, so it's added.
    metal("yellorium", "Yellorium", ER, 0xFFB4A941, "iron", 600, 2.5, 7.5, 15, 0.5, 14, 40,
          T(("silentgear:heavy", 1), ("silentgear:malleable", 1)), 1300, block=f"{ER}:yellorium_block",
          raw=f"{ER}:raw_yellorium")
    metal("cyanite", "Cyanite", ER, 0xFF7BAED9, "iron", 800, 3.0, 7.5, 16, 1.0, 12, 45,
          T(("silentgear:eroded", 1), ("silentgear:heavy", 1)), 1300, block=f"{ER}:cyanite_block")
    metal("blutonium", "Blutonium", ER, 0xFF3C6FE0, "diamond", 1300, 3.5, 8.5, 18, 2.0, 16, 55,
          T(("silentgear:hard", 1), ("silentgear:heavy", 1)), 1400, ingot=f"{BRR}:blutonium_ingot",
          block=f"{ER}:blutonium_block")
    metal("magentite", "Magentite", ER, 0xFFD73DD7, "diamond", 1300, 3.5, 9.0, 18, 1.5, 20, 55,
          T(("silentgear:refractive", 1), ("silentgear:malleable", 1)), 1400, block=f"{ER}:magentite_block")
    metal("ludicrite", "Ludicrite", ER, 0xFF8528B5, "netherite", 1900, 4.5, 9.5, 20, 3.0, 20, 65,
          T(("silentgear:mighty", 1), ("silentgear:lustrous", 1)), 1600, block=f"{ER}:ludicrite_block")
    metal("ridiculite", "Ridiculite", ER, 0xFFC5A1CA, "netherite", 2100, 4.5, 10.0, 21, 3.0, 24, 70,
          T(("silentgear:bounce", 1), ("silentgear:lucky", 1)), 1600, block=f"{ER}:ridiculite_block")
    metal("inanite", "Inanite", ER, 0xFFD90E50, "netherite", 2400, 5.0, 10.0, 22, 3.5, 20, 75,
          T(("silentgear:mighty", 2), ("silentgear:hard", 1)), 1700, block=f"{ER}:inanite_block")
    metal("insanite", "Insanite", ER, 0xFF39A986, "netherite", 2600, 5.5, 11.0, 23, 4.0, 22, 80,
          T(("silentgear:mighty", 2), ("silentgear:accelerate", 1)), 1700, block=f"{ER}:insanite_block")
    gem("anglesite", "Anglesite", ER, 0xFFF1BB23, "diamond", 1100, 3.5, 9.0, 18, 1.5, 22, 55,
        T(("silentgear:refractive", 1), ("silentgear:lustrous", 1)), [f"{ER}:anglesite_crystal"])
    gem("benitoite", "Benitoite", ER, 0xFF6DD4F6, "diamond", 900, 3.0, 9.0, 17, 1.0, 22, 50,
        T(("silentgear:refractive", 1), ("silentgear:heat_resistant", 1)), [f"{ER}:benitoite_crystal"])

    # ---------------------------------------------------------------- Shadered and Shadered+
    # Shadered+: star gold and nebula steel from its star forge (gold and glowstone from a yellow star up, iron and
    # amethyst from a blue star up); neither is tagged, so their items are added. (Shadered's illusorite ore drops a
    # sky block, and nothing gives the illusorite item in survival, so it isn't a material.)
    gem("star_gold", "Star Gold", SKY, 0xFFBD8827, "iron", 700, 3.0, 11.0, 15, 0.5, 26, 50,
        T(("silentgear:lustrous", 1), ("silentgear:stellar", 1)), [f"{SKY}:star_gold_ingot"],
        tag="c:ingots/star_gold", cats=("metal",))
    gem("nebula_steel", "Nebula Steel", SKY, 0xFF8679D8, "diamond", 1500, 4.0, 9.0, 19, 2.0, 18, 60,
        T(("silentgear:sturdy", 1), ("silentgear:stellar", 1)), [f"{SKY}:nebula_steel_ingot"],
        tag="c:ingots/nebula_steel", cats=("metal",))



    # ---------------------------------------------------------------- batch D
    # Eternal Starlight: the Starlight dimension's ores (deepsilver under the Dark Swamp, thermal springstone, starcore,
    # malarite, glacite in the permafrost), amaramber resin from Torreya logs, aethersent from the creteors of its meteor
    # showers, and golem steel from the Starlight Golem; all tagged by the mod
    metal("deepsilver", "Deepsilver", ES, 0xFF9C9ED0, "diamond", 1100, 3.0, 9.0, 17, 1.0, 18, 50,
          T(("silentgear:malleable", 1), ("silentgear:lustrous", 1)), 1300, nugget=f"{ES}:deepsilver_nugget",
          block=f"{ES}:deepsilver_block", raw=f"{ES}:raw_deepsilver")
    metal("amaramber", "Amaramber", ES, 0xFF7A5A6E, "iron", 700, 2.5, 8.5, 15, 0.5, 18, 45,
          T(("silentgear:malleable", 1), ("silentgear:renew", 1)), 1100, nugget=f"{ES}:amaramber_nugget",
          raw=f"{ES}:raw_amaramber")
    metal("thermal_springstone", "Thermal Springstone", ES, 0xFF8A4B5E, "diamond", 1300, 3.5, 8.5, 18, 1.5, 14, 55,
          T(("silentgear:fiery", 1), ("silentgear:heat_resistant", 1)), 1500)
    metal("aethersent", "Aethersent", ES, 0xFF875BA0, "diamond", 1500, 4.0, 9.5, 19, 2.0, 20, 60,
          T(("silentgear:stellar", 1), ("silentgear:light", 1)), 1500, nugget=f"{ES}:aethersent_nugget",
          block=f"{ES}:aethersent_block", raw=f"{ES}:raw_aethersent")
    metal("golem_steel", "Golem Steel", ES, 0xFF65708D, "netherite", 2000, 4.5, 8.0, 21, 3.0, 14, 70,
          T(("silentgear:sturdy", 2), ("silentgear:hard", 1)), 1700, nugget=f"{ES}:golem_steel_nugget",
          block=f"{ES}:golem_steel_block")
    gem("starcore", "Starcore", ES, 0xFFE0874A, "diamond", 1400, 4.0, 10.0, 19, 2.0, 22, 60,
        T(("silentgear:stellar", 1), ("silentgear:refractive", 1)), [f"{ES}:starcore"])
    gem("malarite", "Malarite", ES, 0xFF5E6B72, "diamond", 1100, 3.5, 9.0, 17, 1.5, 20, 55,
        T(("silentgear:lucky", 1), ("silentgear:refractive", 1)), [f"{ES}:malarite"])
    gem("glacite", "Glacite", ES, 0xFF7BA3CB, "diamond", 1100, 3.5, 9.0, 17, 1.0, 20, 55,
        T(("silentgear:brittle", 1), ("silentgear:refractive", 1)), [f"{ES}:glacite_shard"])

    # Ad Astra: one metal per planet the rockets reach (desh on the Moon, ostrum on Mars, calorite on Venus), tagged
    metal("desh", "Desh", AA_, 0xFFB86440, "diamond", 1500, 3.5, 9.0, 19, 2.0, 16, 60,
          T(("silentgear:light", 1), ("silentgear:sturdy", 1)), 1500, nugget=f"{AA_}:desh_nugget",
          block=f"{AA_}:desh_block", raw=f"{AA_}:raw_desh")
    metal("ostrum", "Ostrum", AA_, 0xFFB57B80, "netherite", 1900, 4.0, 9.0, 20, 2.5, 16, 65,
          T(("silentgear:hard", 1), ("silentgear:sturdy", 1)), 1600, nugget=f"{AA_}:ostrum_nugget",
          block=f"{AA_}:ostrum_block", raw=f"{AA_}:raw_ostrum")
    metal("calorite", "Calorite", AA_, 0xFFA22B41, "netherite", 2300, 4.5, 9.5, 22, 3.0, 18, 70,
          T(("silentgear:heat_resistant", 2), ("silentgear:mighty", 1)), 1800, nugget=f"{AA_}:calorite_nugget",
          block=f"{AA_}:calorite_block", raw=f"{AA_}:raw_calorite")

    # PneumaticCraft: compressed iron (iron blown up with TNT, or pressed in the Pressure Chamber), tagged
    metal("compressed_iron", "Compressed Iron", PNC, 0xFF8F8C89, "iron", 650, 2.5, 7.0, 16, 1.0, 12, 40,
          T(("silentgear:heavy", 1), ("silentgear:sturdy", 1)), 1500, block=f"{PNC}:compressed_iron_block")

    # Integrated Dynamics: crystallized menril (from menril trees) and crystallized chorus (chorus fruit, dried); not
    # tagged
    gem("crystalized_menril", "Crystallized Menril", IDY, 0xFF2A8C9E, "iron", 500, 2.0, 9.0, 13, 0.0, 22, 40,
        T(("silentgear:light", 1), ("silentgear:flexible", 1)), [f"{IDY}:crystalized_menril_chunk"],
        tag="c:gems/crystalized_menril")
    gem("crystalized_chorus", "Crystallized Chorus", IDY, 0xFF8A4E8A, "diamond", 800, 3.0, 9.5, 15, 0.5, 24, 50,
        T(("silentgear:light", 1), ("silentgear:refractive", 1)), [f"{IDY}:crystalized_chorus_chunk"],
        tag="c:gems/crystalized_chorus")

    # Enigmatic Legacy Plus: etherium (ore round End cities) and the Nefarious Ingot (netherite and the Wither's soul
    # essence); only tagged c:ingots, so their items are added
    metal("etherium", "Etherium", ELP, 0xFFA1F5F1, "netherite", 2200, 4.5, 10.0, 21, 3.0, 22, 75,
          T(("silentgear:light", 1), ("silentgear:lustrous", 1)), 1700, ingot=f"{ELP}:etherium_ingot",
          nugget=f"{ELP}:etherium_nugget", block=f"{ELP}:etherium_block", raw=f"{ELP}:raw_etherium")
    gem("nefarious", "Nefarious", ELP, 0xFF7816A7, "netherite", 2400, 5.0, 9.5, 22, 3.5, 20, 80,
        T(("silentgear:cursed", 1), ("silentgear:mighty", 2)), [f"{ELP}:evil_ingot"], tag="c:ingots/nefarious",
        cats=("metal",))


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
    ("overcharged_iron", {"main": ["malleable", "accelerate", "sc:energised"]}),
    ("overcharged_gold", {"main": ["soft", "accelerate", "sc:energised"]}),
    ("overcharged_diamond", {"main": ["lustrous", "accelerate", "sc:energised", "sc:static_charge"],
                             "setting": ["sc:static_charge", "mighty"]}),
    ("cast_iron", {"main": ["heavy", "brittle", "sc:cannon_blast"]}),
    ("nethersteel", {"main": ["hard", "fireproof", "sc:cannon_blast", "sc:heavy_blow"]}),
    ("quantum_alloy", {"main": ["light", "accelerate", "sc:quantum_tunnel", "sc:energised"]}),
    ("entro_crystal", {"main": ["refractive", "lustrous", "sc:me_link"], "setting": ["lucky", "lustrous"]}),
    ("entro_ingot", {"main": ["malleable", "refractive", "sc:me_link", "sc:certus_spark"]}),
    # batch C
    ("cupronickel", {"main": ["malleable", "aquatic", "sc:conductive"]}),
    ("battery_alloy", {"main": ["soft", "heavy", "sc:power_core"]}),
    ("stainless_steel", {"main": ["sturdy", "malleable", "sc:hazmat_grip"]}),
    ("kanthal", {"main": ["heat_resistant", "fiery", "sc:thermocouple"]}),
    ("tungsten", {"main": ["heavy", "hard", "sc:dense"]}),
    ("superconductor", {"main": ["accelerate", "light", "sc:flux_capacitor", "sc:insulated"]}),
    ("yellorium", {"main": ["heavy", "malleable", "sc:fission_core"]}),
    ("cyanite", {"main": ["eroded", "heavy", "sc:dense"]}),
    ("blutonium", {"main": ["hard", "heavy", "sc:fission_core"]}),
    ("magentite", {"main": ["refractive", "malleable", "sc:fission_core"]}),
    ("ludicrite", {"main": ["mighty", "lustrous", "sc:fission_core"]}),
    ("ridiculite", {"main": ["bounce", "lucky", "sc:fission_core"]}),
    ("inanite", {"main": ["mighty", "hard", "sc:fission_core", "sc:power_core"]}),
    ("insanite", {"main": ["mighty", "accelerate", "sc:fission_core", "sc:overclocked"]}),
    ("anglesite", {"main": ["refractive", "lustrous", "sc:end_ward"], "setting": ["sc:starlit", "lucky"]}),
    ("star_gold", {"main": ["lustrous", "stellar", "sc:starlit"]}),
    # batch D
    ("deepsilver", {"main": ["malleable", "lustrous", "sc:disjunction"]}),
    ("amaramber", {"main": ["malleable", "renew", "sc:rooted"]}),
    ("thermal_springstone", {"main": ["fiery", "heat_resistant", "sc:kindling"]}),
    ("aethersent", {"main": ["stellar", "light", "sc:starlit"]}),
    ("golem_steel", {"main": ["sturdy", "hard", "sc:heavy_blow"]}),
    ("starcore", {"main": ["stellar", "refractive", "sc:aurora_mend"], "setting": ["sc:starlit", "mighty"]}),
    ("malarite", {"main": ["lucky", "refractive", "sc:hazmat_grip"], "setting": ["lucky", "mighty"]}),
    ("glacite", {"main": ["brittle", "refractive", "sc:deep_freeze"], "setting": ["sc:frostproof", "mighty"]}),
    ("desh", {"main": ["light", "sturdy", "sc:moon_mend"]}),
    ("ostrum", {"main": ["hard", "sturdy", "sc:zero_g"]}),
    ("calorite", {"main": ["heat_resistant", "mighty", "sc:magma_bite"]}),
    ("compressed_iron", {"main": ["heavy", "sturdy", "sc:air_burst"]}),
    ("crystalized_menril", {"main": ["light", "flexible", "sc:verdant"]}),
    ("crystalized_chorus", {"main": ["light", "refractive", "sc:chorus_hop"]}),
    ("etherium", {"main": ["light", "lustrous", "sc:starborn"]}),
    ("nefarious", {"main": ["cursed", "mighty", "sc:soul_leech"]}),
    ("nebula_steel", {"main": ["sturdy", "stellar", "sc:time_warp"]}),
    ("benitoite", {"main": ["refractive", "heat_resistant", "sc:static_charge"],
                   "setting": ["sc:thermocouple", "mighty"]}),
]


# ---------------------------------------------------------------------------------------------- parts
# id: (name, color, categories, items, stage, {part: [traits]}), like compat_036.P
P = {
    # ---- Galosphere
    "pink_salt": ("Pink Salt Shard", 0xFFE59684, ["gem", "basic"], [f"{GAL}:pink_salt_shard"], "E",
                  {"tip": ["sharp", "chipping"]}),
    # ---- Auroral: woven leather and wool infused into shimmerweave
    "shimmerweave": ("Shimmerweave Fabric", 0xFF19B3D9, ["cloth", "intermediate"], [f"{AUR}:shimmerweave_fabric"], "M",
                     {"binding": ["flexible", "chilled"], "lining": ["sc:frostproof", "flexible"], "grip": ["flexible", "chilled"]}),
    # ---- Nature's Aura
    "gold_leaf": ("Gold Leaf", 0xFFCAB926, ["organic", "basic"], [f"{NA}:gold_leaf"], "E",
                  {"fletching": ["sc:keen_flight"], "binding": ["organic", "brilliant"]}),
    "brilliant_fiber": ("Brilliant Fiber", 0xFFACACAC, ["fiber", "intermediate"], [f"{NA}:gold_fiber"], "M",
                        {"cord": [], "binding": ["flexible", "brilliant"]}),
    "ancient_rod": ("Ancient Wood Rod", 0xFF8A4A66, ["wood", "intermediate"], [f"{NA}:ancient_stick"], "M",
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
    "revenant_plate": ("Revenant Plate", 0xFF56525C, ["metal", "advanced"], [f"{NV}:revenant_plate"], "L",
                       {"coating": ["hard", "sc:life_tithe", "sc:dread"]}),
    "sentient_plate": ("Sentient Plate", 0xFF57AEB3, ["metal", "advanced"], [f"{NV}:sentient_plate"], "M",
                       {"coating": ["sturdy", "sc:soul_leech"]}),
    "prismatic_spiritus": ("Prismatic Spiritus Gem", 0xFF6E7DA5, ["gem", "advanced"], [f"{NV}:prismatic_spiritus_gem"],
                           "L", {"setting": ["lucky", "lustrous"]}),
    # ---- Create: New Age wires
    "copper_wire": ("Copper Wire", 0xFFB06A3C, ["metal", "fiber", "basic"], [f"{CNA}:copper_wire"], "E",
                    {"cord": [], "binding": ["flexible", "sc:conductive"]}),
    "overcharged_wire": ("Overcharged Golden Wire", 0xFFD8B54A, ["metal", "fiber", "intermediate"],
                         [f"{CNA}:overcharged_golden_wire"], "M", {"cord": [], "binding": ["sc:energised", "flexible"]}),
    # ---- Create Big Cannons: the spring wire its breeches use
    "spring_wire": ("Spring Wire", 0xFFA08861, ["metal", "fiber", "intermediate"], [f"{CBC}:spring_wire"], "M",
                    {"cord": []}),
    # ---- Shadered+: an amethyst shard that holds a sky
    "sky_crystal": ("Sky Crystal", 0xFF739FF3, ["gem", "intermediate"], [f"{SKY}:sky_crystal"], "M",
                    {"setting": ["sc:sky_walker", "lucky"]}),
    # ---- Eternal Starlight: its crystals, the Thirst Walker's teeth, yeti fur and the Lunar Monstrosity's petals
    "starlight_crystal": ("Starlight Crystal", 0xFF9754A4, ["gem", "intermediate"],
                          [f"{ES}:red_starlight_crystal_shard", f"{ES}:blue_starlight_crystal_shard"], "M",
                          {"setting": ["sc:starlit", "lucky"]}),
    "thioquartz": ("Thioquartz", 0xFFB3BC85, ["gem", "intermediate"], [f"{ES}:thioquartz_shard"], "M",
                   {"tip": ["sharp", "sc:armor_breaker"]}),
    "tooth_of_hunger": ("Tooth of Hunger", 0xFF7A4046, ["organic", "intermediate"], [f"{ES}:tooth_of_hunger"], "M",
                        {"tip": ["jagged", "sc:blood_price"]}),
    "yeti_fur": ("Yeti Fur", 0xFFE6E1D6, ["organic", "intermediate"], "#eternal_starlight:yeti_fur", "M",
                 {"lining": ["sc:frostproof", "flexible"], "grip": ["flexible"]}),
    "tenacious_petal": ("Tenacious Petal", 0xFF473E8C, ["organic", "advanced"], [f"{ES}:tenacious_petal"], "L",
                        {"fletching": ["sc:sapping_shot"], "binding": ["flexible", "renew"]}),
    # ---- Ad Astra: ice shards from the Moon, Mars and Glacio
    "space_ice": ("Ice Shard", 0xFF98B0CF, ["gem", "intermediate"], [f"{AA_}:ice_shard"], "M",
                  {"tip": ["brittle", "sc:deep_freeze"]}),
    # ---- Enigmatic Legacy Plus: the ender rod (blaze rods, an ender eye and astral dust from shulkers)
    "ender_rod": ("Ender Rod", 0xFF1C8A70, ["metal", "advanced"], [f"{ELP}:ender_rod"], "L",
                  {"rod": ["light", "sc:chorus_hop"]}),
    # ---- Apotheosis: the two salvage materials that weren't materials yet (common and epic rarity)
    "mysterious_scrap_metal": ("Mysterious Scrap Metal", 0xFF6E625E, ["metal", "basic"],
                               ["apotheosis:mysterious_scrap_metal"], "E",
                               {"binding": ["malleable"], "coating": ["sc:armor_piercer", "sturdy"]}),
    "arcane_sands": ("Arcane Sands", 0xFF862F86, ["gem", "advanced"], ["apotheosis:arcane_sands"], "L",
                     {"tip": ["sc:rime_strike", "sc:cinder_strike"], "setting": ["sc:overflow", "mighty"]}),
    # ---- Modern Industrialization: rubber sheets from rubber tree sap
    "rubber_sheet": ("Rubber Sheet", 0xFF312C2C, ["organic", "basic"], [f"{MI}:rubber_sheet"], "E",
                     {"lining": ["flexible", "sc:insulated"], "grip": ["flexible", "sc:hazmat_grip"], "binding": ["flexible", "bounce"]}),
    # ---- Extreme Reactors and Bigger Reactors Rework: graphite bars
    "graphite": ("Graphite", 0xFF9A9A9C, ["gem", "basic"], "#c:ingots/graphite", "E",
                 {"rod": ["light", "brittle"]}),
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
    "overcharged_iron": ("machine", 1.0, 1, 0.5, "iron in Create: New Age's energiser (an electric network first)"),
    "overcharged_gold": ("machine", 1.0, 1, 0.5, "gold in the energiser"),
    "cast_iron": ("crafted", 1.0, 1, 0.25, "iron and coal compacted in a heated basin (Create)"),
    "nethersteel": ("crafted", 2.5, 2, 0.25, "netherite scrap with cast iron or steel, mixed superheated (a blaze cake)"),
    "quantum_alloy": ("machine", 2.0, 3, 0.5, "AdvancedAE's reaction chamber: copper, ender pearls and singularity "
                                              "dust in quantum infusion, 200k AE"),
    "entro_ingot": ("crafted", 2.25, 1, 0.0, "entro dust, gold and lapis transformed in water (ExtendedAE)"),
    # batch C
    "cupronickel": ("machine", 1.0, 2, 0.25, "copper and nickel dusts in Modern Industrialization's mixer, smelted"),
    "battery_alloy": ("machine", 1.0, 2, 0.25, "lead and antimony dusts in the mixer, smelted"),
    "stainless_steel": ("machine", 1.5, 3, 0.5, "iron, chromium, nickel and manganese dusts mixed, then the electric "
                                                "blast furnace (32 EU/t)"),
    "kanthal": ("machine", 1.5, 1, 0.25, "stainless steel, chromium and aluminum dusts mixed, then the blast furnace"),
    "tungsten": ("ore", ("overworld", "uncommon"), 3, 0.75, "deep tungsten ore, smelted in the electric blast "
                                                             "furnace (Modern Industrialization)"),
    "superconductor": ("machine", 3.0, 3, 0.5, "iridium, annealed copper, yttrium and neodymium dusts, then the "
                                               "blast furnace at 128 EU/t (late Modern Industrialization)"),
    "yellorium": ("ore", ("overworld", "common"), 1, 0.0, "yellorite ore (Extreme Reactors; uranium in Bigger "
                                                          "Reactors)"),
    "cyanite": ("machine", 1.5, 2, 0.5, "the waste of a running reactor burning yellorium"),
    "blutonium": ("machine", 1.5, 2, 0.25, "cyanite reprocessed (Extreme Reactors) or bred in the reactor (Bigger "
                                           "Reactors)"),
    "magentite": ("machine", 1.5, 1, 0.25, "the waste of a reactor burning blutonium"),
    "ludicrite": ("machine", 2.0, 1, 0.5, "blutonium reprocessed with cyanite"),
    "ridiculite": ("machine", 2.0, 1, 0.25, "ludicrite reprocessed with magentite"),
    "inanite": ("machine", 2.0, 1, 0.25, "ridiculite reprocessed with rossinite"),
    "insanite": ("machine", 2.0, 1, 0.5, "16 benitoite reprocessed with rossinite"),
}
DIFF_GEMS = {
    "allurite": ("ore", ("overworld", "uncommon"), 1, 0.0, "crystal clusters in Galosphere's Crystal Canyons"),
    "lumiere": ("ore", ("overworld", "uncommon"), 1, 0.0, "crystal clusters in Galosphere's Crystal Canyons"),
    "skyjade": ("ore", ("aether", "common"), 1, 0.0, "Aether ore in holystone (Deep Aether)"),
    "aurora_shard": ("crafted", 1.0, 2, 0.25, "frozen petals from aurora blooms, infused in a glacial basin"),
    "overcharged_diamond": ("machine", 2.0, 1, 0.5, "a diamond in the energiser (10,000 energy)"),
    "entro_crystal": ("crafted", 2.0, 2, 0.0, "entro seeds grown from fluix and entro dust (ExtendedAE)"),
    "starcore": ("ore", ("starlight", "rare"), 1, 0.0, "starcore ore in the Starlight dimension"),
    "malarite": ("ore", ("starlight", "uncommon"), 1, 0.0, "malarite ore beneath the Dark Swamp; stranghouls drop it"),
    "glacite": ("ore", ("starlight", "uncommon"), 1, 0.0, "glacite in the Starlight Permafrost"),
    "crystalized_menril": ("crafted", 1.25, 1, 0.0, "filled menril logs on Integrated Dynamics' menril trees, or "
                                                    "dried menril resin"),
    "crystalized_chorus": ("crafted", 2.5, 2, 0.0, "chorus fruit from the End squeezed into liquid chorus and dried"),
    "nefarious": ("crafted", 4.25, 1, 0.5, "netherite, ghast tears and Nefarious Essence, the Wither's soul energy"),
    "anglesite": ("ore", ("end", "uncommon"), 1, 0.0, "anglesite ore in the End (Extreme Reactors)"),
    "benitoite": ("ore", ("nether", "uncommon"), 1, 0.0, "benitoite ore in the Nether (Extreme Reactors)"),
    "deepsilver": ("ore", ("starlight", "common"), 1, 0.25, "deepsilver ore under the Starlight dimension's Dark Swamp "
                                                            "(Eternal Starlight)"),
    "amaramber": ("ore", ("starlight", "common"), 1, 0.0, "resin from stripped Torreya logs in the Torreya Forest"),
    "thermal_springstone": ("ore", ("starlight", "uncommon"), 1, 0.25, "thermal springstone, past the giant plants "
                                                                       "only flames destroy"),
    "aethersent": ("mob", "starlight", 1, 0.0, "the creteors of the Starlight dimension's meteor showers, and "
                                               "aethersent golems"),
    "golem_steel": ("boss", ("starlight", 1, "Starlight Golem"), 1, 0.0, "the Starlight Golem's oxidized golem steel, "
                                                                        "smelted clean"),
    "desh": ("ore", ("moon", "common"), 1, 0.5, "desh ore on the Moon (Ad Astra; a tier 1 rocket)"),
    "ostrum": ("ore", ("mars", "common"), 1, 0.5, "ostrum ore on Mars (a tier 2 rocket, built from desh)"),
    "calorite": ("ore", ("venus", "common"), 1, 0.5, "calorite ore on Venus (a tier 3 rocket, built from ostrum)"),
    "compressed_iron": ("crafted", 1.25, 2, 0.0, "iron blown up with TNT (some is lost), or pressed in PneumaticCraft's "
                                                 "Pressure Chamber"),
    "etherium": ("ore", ("end", "rare"), 1, 0.5, "etherium ore round End cities, mined with a diamond pickaxe "
                                                 "(Enigmatic Legacy Plus)"),
    "star_gold": ("machine", 2.0, 2, 0.5, "gold and glowstone in Shadered+'s star forge, from a yellow star up"),
    "nebula_steel": ("machine", 2.5, 2, 0.5, "iron and amethyst in the star forge, from a blue star up"),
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
    "copper_wire": ("crafted", 1.0, 2, 0.0, "copper plates cut on a mechanical saw (Create)"),
    "overcharged_wire": ("machine", 1.0, 3, 0.5, "overcharged gold pressed into sheets and cut"),
    "spring_wire": ("crafted", 1.0, 2, 0.0, "iron worked in Create (Create Big Cannons)"),
    "mysterious_scrap_metal": ("crafted", 1.25, 1, 0.0, "salvaged from common affix gear (Apotheosis, Haven world "
                                                        "tier)"),
    "arcane_sands": ("crafted", 3.5, 1, 0.0, "salvaged from epic affix gear, common from the Summit world tier "
                                             "(after the Wither)"),
    "starlight_crystal": ("ore", ("starlight", "common"), 1, 0.0, "starlight crystal clusters, and crystallized "
                                                                  "moths"),
    "thioquartz": ("ore", ("starlight", "uncommon"), 1, 0.0, "thioquartz clusters; stranghouls barter it"),
    "tooth_of_hunger": ("mob", "starlight", 1, 0.0, "thirst walkers in the Starlight dimension"),
    "yeti_fur": ("mob", "starlight", 1, 0.0, "yetis in the Starlight dimension"),
    "tenacious_petal": ("boss", ("starlight", 1, "Lunar Monstrosity"), 1, 0.0, "the Lunar Monstrosity"),
    "space_ice": ("ore", ("moon", "common"), 1, 0.5, "ice shard ore on the Moon, Mars and Glacio (Ad Astra)"),
    "ender_rod": ("crafted", 2.5, 1, 0.0, "blaze rods, an ender eye and astral dust from End shulkers"),
    "sky_crystal": ("crafted", 1.25, 1, 0.0, "an amethyst shard crafted with a sky block or sky liquid (Shadered+)"),
    "rubber_sheet": ("crafted", 1.0, 2, 0.0, "rubber tree sap pressed into sheets (Modern Industrialization)"),
    "graphite": ("crafted", 1.0, 1, 0.0, "coal or charcoal smelted with gravel (the reactor mods)"),
}
# materials each is made from, as in metal_difficulty.FROM
DIFF_FROM = {"kanthal": ["stainless_steel"], "blutonium": ["cyanite"], "magentite": ["blutonium"],
             "ludicrite": ["blutonium", "cyanite"], "ridiculite": ["ludicrite", "magentite"],
             "inanite": ["ridiculite"], "insanite": ["benitoite", "inanite"]}
DIFF_MOD_ORDER = {
    "galosphere": [["palladium", "allurite", "lumiere"]],
    "deep_aether": [["skyjade"], ["stratus"]],
    "naturesaura": [["infused_iron", "tainted_gold"], ["sky_ingot"], ["depth_ingot"]],
    "create_new_age": [["overcharged_iron", "overcharged_gold"], ["overcharged_diamond"]],
    "createbigcannons": [["cast_iron"], ["nethersteel"]],
    "extendedae": [["entro_crystal"], ["entro_ingot"]],
    "modern_industrialization": [["cupronickel", "battery_alloy"], ["stainless_steel"], ["kanthal", "tungsten"],
                                 ["superconductor"]],
    "skyblocks": [["star_gold"], ["nebula_steel"]],
    "eternal_starlight": [["amaramber", "deepsilver"], ["thermal_springstone", "malarite", "glacite"],
                          ["aethersent", "starcore"], ["golem_steel"]],
    "ad_astra": [["desh"], ["ostrum"], ["calorite"]],
    "integrateddynamics": [["crystalized_menril"], ["crystalized_chorus"]],
    "enigmaticlegacyplus": [["etherium"], ["nefarious"]],
    "bigreactors": [["yellorium"], ["cyanite"], ["blutonium"], ["magentite"], ["ludicrite"], ["ridiculite"],
                    ["inanite"], ["insanite"]],
}
# Neo Vitae's dungeons: entered through its own portal once its altar is going (a mod's mid-game), and full of demons
DIM = {"vitae": 1.0,
       # Eternal Starlight's dimension (through Portal Ruins the Gatekeeper guards); Ad Astra's planets, one rocket tier
       # each, all of them past the fuel refining the first rocket needs
       "starlight": 1.25, "moon": 1.75, "mars": 2.25, "venus": 2.75}
DIM_DANGER = {"vitae": 0.25}
DIM_NAMES = {"vitae": "Neo Vitae's dungeons", "starlight": "Eternal Starlight's Starlight dimension",
             "moon": "Ad Astra's Moon", "mars": "Ad Astra's Mars", "venus": "Ad Astra's Venus"}
TIME = {"shimmersteel": (0.25, "auroras come every few nights"), "aurora_shard": (0.25, "auroras come every few nights"),
        "entro_crystal": (0.25, "entro seeds grow slowly"),
        "aethersent": (0.25, "meteor showers come only some nights")}
DANGER = {}


# ---------------------------------------------------------------------------------------------- the rest
MOD_NAMES = {GAL: "Galosphere", DA: "Deep Aether", AUR: "Auroral", NA: "Nature's Aura", NV: "Neo Vitae",
             CNA: "Create: New Age", CBC: "Create Big Cannons", AAE: "AdvancedAE", EAE: "ExtendedAE",
             MI: "Modern Industrialization", ER: "Extreme Reactors", BRR: "Bigger Reactors Rework",
             SKY: "Shadered+", ES: "Eternal Starlight", AA_: "Ad Astra", PNC: "PneumaticCraft: Repressurized",
             IDY: "Integrated Dynamics", ELP: "Enigmatic Legacy Plus"}
SECTIONS = {"Magic mods": {NA, NV, ELP}, "Adventure and boss mods": {GAL, DA, AUR, ES},
            "Tech mods": {CNA, CBC, AAE, EAE, MI, ER, BRR, SKY, AA_, PNC, IDY}}
SET_THEME = {"stratus": "sky", "sky_ingot": "sky", "depth_ingot": "shadow", "hellforged": "blood",
             "shimmersteel": "frost", "aurora_shard": "star", "nethersteel": "ember", "quantum_alloy": "tech",
             "entro_ingot": "tech", "entro_crystal": "tech", "overcharged_diamond": "energy",
             "superconductor": "energy", "battery_alloy": "energy", "stainless_steel": "tech", "kanthal": "ember",
             "tungsten": "bulwark", "cupronickel": "tech", "yellorium": "energy", "blutonium": "energy",
             "magentite": "energy", "ludicrite": "energy", "ridiculite": "bounce", "inanite": "energy",
             "insanite": "energy", "anglesite": "ender", "benitoite": "ember",
             "star_gold": "star", "deepsilver": "frost", "amaramber": "verdant", "thermal_springstone": "ember",
             "aethersent": "star", "golem_steel": "bulwark", "starcore": "star", "malarite": "fortune",
             "glacite": "frost", "desh": "sky", "ostrum": "sky", "calorite": "ember", "compressed_iron": "tech",
             "crystalized_menril": "tech", "crystalized_chorus": "ender", "etherium": "void", "nefarious": "soul", "nebula_steel": "star"}


def define_traits(trait, hook, reveal, crepair, ceffect, energy, TOOL, attr=None):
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
    trait("energised", "Energised", "Holds 60k FE per level (charge it like any energy item); each hit spends 250 FE "
          "for 6% more damage per level", [energy(60000), hook("energy_strike", value=0.06, cost=250)],
          conditions=TOOL)
    trait("cannon_blast", "Cannon Blast", "Every 6th swing goes off like a shell: 2 damage per level to the enemies "
          "around the target, and knocks them back (never players, pets or villagers; no block damage)",
          [hook("cannon_blast", value=2, amount=6)], conditions=TOOL)
    trait("fission_core", "Fission Core", "Like a small reactor: holds 80k FE per level and makes 40 FE a second per "
          "level on its own; each hit spends 200 FE for 5% more damage per level",
          [energy(80000, 0, 40), hook("energy_strike", value=0.05, cost=200)], conditions=TOOL)
    # Apotheosis: its stats (Apothic Attributes), and two mechanics of our own that also work on its bosses
    AA = "apothic_attributes"
    trait("rime_strike", "Rime Strike", "Hits deal 0.75 extra cold damage per level and slow the target (Apotheosis "
          "cold damage)", [attr(f"{AA}:cold_damage", [0.75, 1.5, 2.25, 3.0])], max_level=4, mod=AA, conditions=TOOL)
    trait("cinder_strike", "Cinder Strike", "Hits deal 0.75 extra fire damage per level and set the target alight "
          "(Apotheosis fire damage)", [attr(f"{AA}:fire_damage", [0.75, 1.5, 2.25, 3.0])], max_level=4, mod=AA,
          conditions=TOOL)
    trait("giant_slayer", "Giant Slayer", "Hits deal 1% of the target's current health per level as extra damage "
          "(Apotheosis)", [attr(f"{AA}:current_hp_damage", [0.01, 0.02, 0.03, 0.04])], max_level=4, mod=AA,
          conditions=TOOL)
    trait("overflow", "Overflow", "5% of the damage you deal per level becomes an absorption shield (Apotheosis "
          "overheal)", [attr(f"{AA}:overheal", [0.05, 0.1, 0.15, 0.2])], max_level=4, mod=AA)
    trait("armor_piercer", "Armor Piercer", "Hits ignore 1 point of the target's armor per level (Apotheosis armor "
          "pierce)", [attr(f"{AA}:armor_pierce", [1.0, 2.0, 3.0, 4.0])], max_level=4, mod=AA, conditions=TOOL)
    trait("quickdraw", "Quickdraw", "Draw bows, crossbows and tridents 10% faster per level (Apotheosis draw speed)",
          [attr(f"{AA}:draw_speed", [0.1, 0.2, 0.3, 0.4])], max_level=4, mod=AA)
    trait("champion_bane", "Champion's Bane", "15% more damage per level to Apotheosis bosses and elites, and to "
          "any other boss", [hook("champion_bane", value=0.15)], conditions=TOOL)
    trait("capturing", "Capturing", "Kills have a 1% chance per level to drop the mob's spawn egg, like Apotheosis' "
          "Capturing (never from bosses)", [hook("capturing", value=0.01)], conditions=TOOL)
    # batch D mechanics: Ostrum's low gravity, PneumaticCraft's air bursts, Integrated Dynamics' chorus blink
    trait("zero_g", "Zero-G", "Hits lift the target off the ground for half a second per level, like Mars' thin "
          "gravity", [hook("zero_g", value=0.5)], conditions=TOOL)
    trait("air_burst", "Air Burst", "Every 5th swing lets out a burst of compressed air round the target: a little "
          "damage and a shove to the enemies near it (never players, pets or villagers)",
          [hook("cannon_blast", value=0.5, amount=5)], conditions=TOOL)
    trait("chorus_hop", "Chorus Hop", "Sneak and jump to blink 3 blocks ahead per level (4 s cooldown), like chorus "
          "fruit", [hook("blink", value=3, interval=4)])
    # bow traits, on bowstrings (the cord only goes on bows and crossbows); read off the bow that fired the arrow
    trait("deadeye", "Deadeye", "Arrows deal 5% more damage per level for every 10 blocks to the target, up to 30",
          [hook("deadeye", value=0.05)])
    trait("point_blank", "Point Blank", "Arrows deal 8% more damage per level to a target within 6 blocks",
          [hook("point_blank", value=0.08)])
    trait("steady_aim", "Steady Aim", "Arrows deal 8% more damage per level while you're sneaking",
          [hook("steady_aim", value=0.08)])
    trait("fletcher", "Fletcher", "An arrow that hits has a 10% chance per level to come back to your inventory",
          [hook("fletcher", value=0.1)])
    trait("quantum_tunnel", "Quantum Tunnel", "Sneak and jump to blink 6 blocks ahead per level (4 s cooldown)",
          [hook("blink", value=6, interval=4)])


def gives(give):
    """Who gets which trait beyond the trait sets above (the mechanic of each mod is in its sets)."""
    give("armor_shredder", 2, "luminous_crystal", part="tip")  # moved from the godforged pearl's tip
    # bowstrings: long-range strings (cannon springs, carbon fibre, the Twilight Forest's red thread, soulwoven silk),
    # close-range ones (tendons and tentacles, twistytwig), ones that bring arrows back (silks and enchanted strings),
    # and ones for patient shots (quartz, magic threads, the warden's tendril)
    give("deadeye", 1, "spring_wire", part="cord", fixed=True)
    give("deadeye", 2, "carbon_fibre", "red_thread", part="cord", fixed=True)
    give("deadeye", 3, "soulwoven_silk", part="cord", fixed=True)
    give("point_blank", 1, "twistytwig", part="cord", fixed=True)
    give("point_blank", 2, "elastic_tendon", "lost_tentacle", part="cord", fixed=True)
    give("fletcher", 1, "silk", "golden_string", part="cord", fixed=True)
    give("fletcher", 2, "enchanted_string", "red_string", part="cord", fixed=True)
    give("steady_aim", 1, "quartz_fiber", "blank_thread", "magebloom_fiber", part="cord", fixed=True)
    give("steady_aim", 2, "esoteric_spool", "warden_tendril", part="cord", fixed=True)
