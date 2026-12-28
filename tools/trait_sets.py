"""Every material's traits, chosen for what the material is and where it sits in progression.

Each material gets the traits that make sense for it: its signature trait (traits.py, ASSIGN) plus as many of Silent
Gear's own traits and ours as fit its theme. There is no cap on the count, and traits repeat across materials on
purpose: not every pack has every mod, and a part (coating, tip, grip, binding...) carrying a trait is a way to
upgrade gear with it.

Strength follows progression, so there is always something stronger waiting:
- stage E (early game: wood, stone, iron tier, common drops)   -> traits at level 1, drawbacks at 2
- stage M (mid game: diamond tier, mid bosses, uncommon drops) -> level 2, drawbacks at 1
- stage L (late game: netherite tier, big bosses, the End)     -> level 3, drawbacks at 1
- stage X (endgame: Allthemodium tier, chaos, awakened)        -> level 4, drawbacks at 1
Levels never go above a trait's maximum. A trait written "name+1" or "name-1" sits one level off its stage;
"name=2" is exactly level 2. Names are Silent Gear traits unless they start with "sc:" (ours).

The material's stage comes from its harvest tier, unless the entry sets stage=. Coatings and gem settings that a
material has but doesn't list take its main traits one level lower (settings: its first two), so a high-tier
coating is an upgrade that carries the material's traits onto other gear.
"""

STAGE_LEVEL = {"E": 1, "M": 2, "L": 3, "X": 4}
DRAWBACK_LEVEL = {"E": 2, "M": 1, "L": 1, "X": 1}
DRAWBACKS = {"brittle", "cursed", "soft", "crude", "heavy", "bending", "dulling", "eroded", "flammable"}
TIER_STAGE = {"wood": "E", "stone": "E", "iron": "E", "diamond": "M", "gobber": "L", "ironwood": "M",
              "steeleaf": "M", "knightmetal": "M", "netherite": "L", "fiery": "L", "gobber_nether": "L",
              "gobber_end": "L", "allthemodium": "X", "vibranium": "X", "unobtainium": "X",
              "allthemodium_alloy": "X"}

S = {}
STAGE = {}


def t(mat, stage=None, **parts):
    S[mat] = parts
    if stage:
        STAGE[mat] = stage


# ======================================================================= metals and alloys
# --- early
t("andesite_alloy", main=["sc:wrench", "malleable", "crude", "sc:knockback"], rod=["crude"], tip=["malleable"])
t("conductive_alloy", main=["malleable", "accelerate"])
t("constantan", main=["sc:bonded", "malleable", "heat_resistant", "chilled"])
t("quartz_enriched_copper", main=["refractive", "malleable"])
t("quartz_enriched_iron", main=["refractive", "sturdy"])
t("chrome", main=["hard", "lustrous", "sturdy"])
t("nichrome", main=["heat_resistant", "flame_ward", "malleable"])
t("wrought_iron", main=["sc:bonded", "heavy", "sturdy", "bastion"])
t("pewter", main=["holy", "malleable"])
t("arcane_gold", main=["holy", "brilliant", "gold_digger"])
t("arcane_silver", main=["holy", "lustrous", "malleable"])
t("hallowed_gold", main=["holy+1", "brilliant", "gold_digger"])
t("deorum", main=["holy", "lucky", "brilliant", "gold_digger"])
t("thaumium", main=["lustrous", "malleable", "renew"])
t("salis", main=["lucky", "lustrous", "flexible"])
t("silverleaf", main=["light", "holy", "organic", "sc:bountiful_harvest"])
t("fibric", main=["flexible", "light", "bending"])
t("ferricore", main=["malleable", "sturdy", "magnetic"])
t("blazegold", main=["fiery", "flame_ward", "heat_resistant", "brilliant"])
t("energetic_alloy", main=["accelerate", "lustrous"])
t("energized_steel", main=["accelerate", "sturdy", "jagged"])
t("pulsating_alloy", main=["void_ward", "flexible", "light"])
t("soularium", main=["sc:soulbound", "sc:withering", "ancient", "cursed"])
t("artronic_gold", main=["accelerate", "brilliant", "gold_digger"])
t("enchanted_metal", main=["brilliant", "lucky", "sc:experience_mend"])
t("prosperity", main=["lucky+1", "fortunate", "gold_digger"])
t("inferium", main=["sc:replant", "organic", "fortunate", "sc:bountiful_harvest"])
t("prudentium", main=["sc:replant", "organic", "fortunate", "lucky", "sc:bountiful_harvest"])
t("soulium", main=["holy", "organic", "ancient"])

# --- mid
t("ancient_metal", main=["ancient", "hard", "bastion"])
t("black_steel", main=["heavy", "sturdy", "sc:knockback"])
t("crimson_alloy", main=["jagged", "cursed", "sharp", "sc:blood_price"])
t("crimson_metal", main=["jagged", "cursed", "sc:blood_price"])
t("cthonic_gold", setting=["sc:gilded", "lucky"], main=["gold_digger", "malleable", "ancient"])
t("dark_steel", main=["sturdy", "hard", "bastion"])
t("demon_metal", main=["fiery", "cursed", "heat_resistant"])
t("dream_metal", main=["moonwalker", "lustrous", "kitty_vision"])
t("evil_infused_iron", main=["cursed", "mighty", "sc:withering"])
t("ghost_ingot", main=["light", "void_ward", "moonwalker"])
t("iridium", main=["sc:radiation_shield", "hard", "lustrous", "sturdy"])
t("knightly_ingot", main=["sc:set_knight", "adamant", "sturdy", "bastion", "sc:ghast_bane"])
t("ironwood_ingot", main=["organic", "malleable", "renew"], rod=["malleable", "organic"])
t("steeleaf_ingot", main=["sc:replant", "organic", "malleable", "fortunate", "flexible"], fletching=["organic", "light"])
t("malignant_pewter", main=["sc:weakening", "sturdy", "cursed"])
t("mithrillium", main=["light", "malleable", "lustrous"])
t("obsidiansteel", main=["sturdy", "flame_ward", "heat_resistant", "bastion"])
t("soul_stained_steel", main=["sc:weakening", "cursed", "holy"])
t("starmetal", main=["stellar", "lustrous", "refractive"])
t("vibrant_alloy", main=["accelerate", "light", "lustrous"])
t("void_metal", main=["cursed", "void_ward", "jagged"], stage="L")
t("zeiton_steel", main=["accelerate", "sturdy", "hard"])
t("gobber", main=["lucky", "flexible", "malleable"])
t("imperium", main=["sc:replant", "organic", "fortunate", "lucky"])
t("tertium", main=["sc:replant", "organic", "fortunate", "lucky"])

# --- late
t("adaminite", main=["renew", "hard", "adamant", "mighty-1"], stage="X")
t("charged_void_metal", main=["renew", "void_ward", "accelerate", "jagged"])
t("cursium", main=["sc:soulbound", "sc:withering", "cursed", "renew-1"])
t("dark_matter", main=["sc:unbreakable", "hard", "mighty", "malleable"], stage="X")
t("draconium", main=["magnetic", "hard", "sturdy"])
t("dragonsteel_fire", main=["sc:dragon_strike_fire", "sc:set_dragonfire", "fiery", "flame_ward", "malleable", "heat_resistant", "chilled-2"], stage="X")
t("dragonsteel_ice", main=["sc:dragon_strike_ice", "sc:set_frost", "chilled", "snow_walker", "malleable", "venom-1"], stage="X")
t("dragonsteel_lightning", main=["sc:dragon_strike_lightning", "sc:set_storm", "accelerate", "light", "malleable", "swift_swim-1"], stage="X")
t("dwarf_star_alloy", main=["sc:radiation_shield", "hard", "heavy", "bastion", "crushing"])
t("eclipse_alloy", main=["renew", "void_ward", "kitty_vision", "moonwalker"])
t("end_steel", main=["sturdy", "void_ward", "bastion", "sc:recall"])
t("enderite", main=["void_ward", "accelerate", "reach", "sc:recall"])
t("fiery_ingot", main=["fiery", "flame_ward", "heat_resistant"])
t("gobber_end", main=["sc:set_ender_wings", "sc:unbreakable", "void_ward", "renew", "lucky", "flexible"])
t("gobber_nether", main=["heat_resistant", "flexible", "flame_ward", "lucky"])
t("mithminite", main=["renew", "stellar", "mighty-1", "void_ward"], stage="X")
t("supremium", main=["sc:replant", "organic", "fortunate", "lucky"], stage="X")
t("awakened_supremium", main=["sc:replant", "organic", "fortunate", "lucky", "renew-1"], stage="X")
t("insanium", main=["sc:replant", "organic", "fortunate", "lucky", "accelerate", "renew-1"], stage="X")

# --- endgame
t("allthemodium", main=["sc:unbreakable", "malleable", "crushing", "brilliant", "heat_resistant", "flame_ward"])
t("vibranium", main=["sc:unbreakable", "malleable", "crushing", "flame_ward", "light", "accelerate-1"])
t("unobtainium", main=["sc:unbreakable", "malleable", "crushing", "void_ward", "renew-1", "mighty-1"])
t("vibranium_allthemodium_alloy", main=["sc:unbreakable", "malleable", "crushing", "flame_ward", "light", "reach-1"])
t("unobtainium_allthemodium_alloy", main=["sc:unbreakable", "malleable", "crushing", "void_ward", "flame_ward", "renew-1"])
t("unobtainium_vibranium_alloy", main=["sc:unbreakable", "malleable", "crushing", "void_ward", "cure_wither", "light", "mighty-1"])
t("awakened_draconium", main=["sc:set_draconic", "magnetic", "renew", "flame_ward", "sturdy", "void_ward"])
t("red_matter", main=["sc:set_red_matter", "sc:unbreakable", "mighty", "hard", "malleable", "accelerate-1"])

# ======================================================================= gems and crystals
# --- early
t("amber", main=["organic", "light"], setting=["organic", "lucky"])
t("arcane_crystal", main=["brilliant", "lustrous", "lucky"])
t("artron_crystal", setting=["sc:artron_spark", "sc:swiftness"], main=["accelerate", "lustrous"])
t("black_quartz", setting=["sc:shade", "kitty_vision"], main=["refractive", "jagged", "cursed"])
t("blazing_crystal", setting=["sc:fiery_forge", "mighty"], main=["flame_ward", "heat_resistant", "fiery"])
t("certus_quartz", setting=["sc:grasp", "lucky"], main=["refractive", "brittle", "imperial"])
t("charged_certus_quartz", setting=["sc:grasp", "sc:frenzy"], main=["refractive", "lustrous", "accelerate"])
t("cinnabar", setting=["sc:quicksilver", "cure_poison"], main=["brittle", "venom", "lustrous"])
t("citrine_shard", main=["brilliant", "lucky"])
t("dark_gem", setting=["sc:shade", "sc:lucid"], main=["cursed", "void_ward", "sc:withering"])
t("enori_crystal", main=["sturdy", "bastion"])
t("enticing_crystal", main=["lucky", "brilliant"])
t("fluorite", setting=["sc:lucid", "lucky"], main=["refractive", "lustrous"])
t("moonstone_shard", main=["moonwalker", "lustrous"])
t("myalite_crystal", main=["refractive", "lustrous", "reach"])
t("onyx_shard", main=["hard", "bastion"])
t("palis_crystal", main=["brilliant", "lucky", "aquatic"])
t("pulsating_crystal", setting=["sc:sky_walker", "sc:bounding"], main=["accelerate", "void_ward"])
t("restonia_crystal", setting=["sc:frenzy", "mighty"], main=["accelerate", "fiery"])
t("rock_crystal", setting=["sc:starlit", "sc:farsight"], main=["stellar", "refractive", "lustrous"])
t("selenite", main=["moonwalker", "holy", "lustrous"])
t("source_gem", main=["sc:spellbound", "brittle", "sc:mana_regen", "lustrous"], rod=["lustrous", "sc:mana_regen"],
  setting=["sc:spell_damage", "sc:mana_boost"], tip=["holy", "sc:spell_damage"])
t("time_crystal", setting=["sc:frenzy", "sc:swiftness"], main=["accelerate", "lustrous"])
t("topaz_shard", main=["lustrous", "kitty_vision"])
t("void_crystal", setting=["sc:shade", "cursed"], main=["cursed", "jagged", "void_ward"])
t("carminite", main=["jagged", "fiery", "refractive"], coating=["jagged", "fiery"], setting=["mighty", "sc:ward_shell"],
  stage="M")
t("diamatine_crystal", setting=["sc:ward_shell", "bastion"], main=["hard", "sturdy", "imperial"])
t("emeradic_crystal", main=["lucky", "imperial", "fortunate"])

# --- mid
t("blue_geode", main=["swift_swim", "aquatic", "turtle"])
t("celestial_crystal", setting=["sc:starlit", "sc:starlight_lens"], main=["stellar", "lustrous", "refractive"])
t("celestigem", main=["lustrous", "light", "moonwalker"])
t("corrupted_arcane_crystal", setting=["cursed", "sc:shade"], main=["cursed", "brilliant", "jagged"])
t("ender_crystal", main=["void_ward", "reach", "magnetic"])
t("fluix", setting=["sc:grasp", "magnetic"], main=["refractive", "lustrous", "accelerate"])
t("ianthium", main=["lucky", "accelerate", "imperial"])
t("iesnium", main=["accelerate", "void_ward", "lustrous"])
t("niotic_crystal", setting=["sc:swiftness", "sc:bounding"], main=["accelerate", "lustrous", "sturdy"])
t("paltaeria", main=["flutter", "light", "moonwalker"])
t("red_geode", setting=["mighty", "sc:ravager"], main=["fiery", "heat_resistant"])
t("rifting", main=["void_ward", "reach", "light"])
t("shadow_gem", main=["cursed", "jagged", "kitty_vision"])
t("spirit_attuned_gem", main=["void_ward", "lucky", "holy"])
t("spirited_crystal", setting=["sc:spirited", "sc:swiftness"], main=["accelerate", "light", "flutter"])
t("stratine", main=["heavy", "hard", "bastion"])
t("vibrant_crystal", setting=["sc:stampede", "sc:swiftness"], main=["accelerate", "lustrous", "ancient"])
t("weather_crystal", setting=["sc:aer_cap", "sc:tidal"], main=["aquatic", "flutter", "accelerate"])
t("zeiton", main=["accelerate", "lustrous"])

# --- late and endgame
t("nitro_crystal", main=["accelerate", "magnetic", "light"])
t("prescient_crystal", main=["accelerate", "lucky", "reach"])
t("purple_geode", main=["void_ward", "stellar", "bastion"])
t("primordial_pearl", main=["renew", "stellar", "lucky", "void_ward"], stage="X")
t("chaos_heart", main=["sc:energy_core", "mighty", "void_ward", "accelerate", "jagged"], setting=["mighty-1", "void_ward"])

# ======================================================================= creature drops (main materials)
t("bear_fur", main=["rustic", "bastion", "soft"], grip=["soft"], lining=["bastion", "organic", "sc:beastmaster"], stage="E")
t("arctic_fur", main=["soft", "snow_walker", "bastion"], grip=["soft"], lining=["sc:snow_queen_bane", "bastion", "snow_walker"], stage="M")
t("alpha_yeti_fur", main=["sc:snow_queen_bane", "snow_walker", "chilled", "bastion", "mighty-1"], grip=["sturdy", "chilled"],
  lining=["sturdy", "snow_walker", "bastion"], stage="L")
t("centipede_leg", main=["flexible", "organic", "venom-1"], lining=["flexible"], stage="M")
t("chains", main=["crude", "sturdy", "heavy"], binding=["sturdy", "crude"], stage="E")
t("cockroach_wing", main=["sturdy", "light", "flutter"], fletching=["sturdy"], stage="E")
t("crocodile", main=["turtle", "flexible", "aquatic"], stage="E")
t("dropbear_claw", tip=["sharp", "jagged"], stage="M")
t("dried_kelp", main=["soft", "swift_swim"], grip=["soft"], lining=["swift_swim"], fletching=["light"], binding=["flexible"], cord=["flexible"], stage="E")
t("ender_pearl", main=["brittle", "moonwalker", "void_ward"], setting=["sc:shade", "void_ward"], stage="M")
t("froststalker_horn", tip=["chilled", "sharp"], stage="M")
t("gazelle_horn", tip=["sc:swiftness", "light"], stage="E")
t("moose_antler", main=["crude", "organic", "sc:knockback"], stage="E")
t("naga_scale", main=["sc:lich_bane", "flexible", "aquatic", "turtle"], grip=["flexible"], lining=["flexible", "aquatic"], stage="M")
t("nautilus_shell", main=["aquatic", "chipping", "turtle", "bastion"], setting=["aquatic", "swift_swim"], stage="M")
t("rocky_shell", main=["crushing", "crude", "bastion"], rod=["chipping", "crude"], stage="E")
t("rotten_flesh", main=["yummy"], lining=["soft"], grip=["soft"], stage="E")
t("serpent_tooth", tip=["sharp", "fiery"], stage="M")
t("serrated_shark_tooth", tip=["sharp", "jagged"], stage="M")
t("shark_tooth", tip=["sharp"], stage="E")
t("spiked_scute", main=["turtle", "bastion", "sc:spiked"], stage="M")
t("tarantula_hawk_wing", main=["flexible", "light", "venom"], fletching=["light"], stage="M")
t("whale_tooth", main=["aquatic"], tip=["aquatic", "chipping"], stage="M")

# ======================================================================= part-only materials
# --- early
t("antlion_fur", grip=["flexible"], lining=["heat_resistant", "flexible"], stage="E")
t("bison_fur", coating=["rustic", "snow_walker", "bastion"], lining=["sc:frostproof", "flexible"], stage="E")
t("bonded_leather", grip=["flexible"], lining=["flexible", "bastion"], binding=["flexible"], stage="E")
t("dark_stick", rod=["cursed", "flexible"], stage="E")
t("dielectric_rod", rod=["sturdy", "flexible"], stage="E")
t("edelwood", rod=["lucky", "flexible", "organic"], stage="E")
t("enchanted_string", binding=["flexible", "lucky"], stage="E")
t("fish_bones", rod=["chipping", "aquatic"], stage="E")
t("golden_string", binding=["brilliant", "flexible", "lucky"], stage="E")
t("hemp_fabric", grip=["sc:bonded", "flexible"], lining=["flexible", "light"], binding=["sc:hardy", "flexible"], stage="E")
t("hemp_fiber", binding=["flexible"], stage="E")
t("kangaroo_hide", grip=["flexible"], lining=["flexible", "light"], binding=["flexible"], stage="E")
t("lizzy_scale", coating=["flexible", "bastion"], stage="E")
t("magma_cream", coating=["bounce", "ignite", "heat_resistant"], stage="E")
t("mantis_claw", tip=["jagged", "sharp", "sc:grievous_wounds"], stage="E")
t("plastic", rod=["flexible", "light"], stage="E")
t("prismarine_rod", rod=["aquatic", "swift_swim"], stage="E")
t("racoon_tail", binding=["sc:shade", "lucky"], grip=["sc:plunderer", "lucky"], lining=["sc:shade", "light"], stage="E")
t("weeping_vines", cord=["flexible"], stage="E")
t("twisting_vines", cord=["flexible"], stage="E")
t("red_thread", binding=["flexible", "lucky"], stage="E")
t("rope", binding=["sturdy", "flexible"], grip=["sturdy"], stage="E")
t("silk", binding=["flexible", "light"], grip=["flexible", "light"], stage="E")
t("thrasher_tooth", tip=["jagged", "aquatic"], stage="E")
t("treated_wood", rod=["flexible", "sturdy"], stage="E")
t("wild_vines", binding=["organic", "flexible"], stage="E")
t("worm_tooth", tip=["chipping", "crushing"], stage="E")
t("taint_fibre", binding=["cursed", "flexible"], stage="E")
t("thaumic_fabric", grip=["flexible"], lining=["flexible", "light"], binding=["flexible"], stage="E")

# --- mid
t("arcane_dragon_scale", coating=["fireproof", "flame_ward", "heat_resistant"], stage="M")
t("basilisk_fang", tip=["venom", "jagged"], stage="M")
t("blood_sac", coating=["bastion", "renew"], stage="M")
t("disjunction_cloth", grip=["flexible", "cure_poison"], lining=["flexible", "cure_poison"], binding=["flexible", "sc:dispel"], stage="M")
t("echo_shard", rod=["ancient", "flexible", "kitty_vision"], stage="M")
t("elastic_tendon", binding=["flexible", "sc:swiftness"], cord=["flexible"], stage="M")
t("elderscale", coating=["aquatic", "sturdy", "turtle"], stage="M")
t("emperors_cloth", grip=["sc:trophy_hunter", "brilliant", "flexible"], lining=["flexible", "lucky"], binding=["sc:trophy_hunter", "flexible"], stage="M")
t("enchanted_fabric", grip=["flexible", "lucky"], lining=["flexible", "lucky"], binding=["flexible", "lucky"], stage="M")
t("farseer_arm", rod=["flexible", "reach", "kitty_vision"], stage="M")
t("hemolymph_sac", coating=["bastion", "cure_poison"], stage="M")
t("karkinos_claw", tip=["crushing", "aquatic"], stage="M")
t("koboleton_bone", rod=["flexible", "holy-1"], stage="M")
t("komodo_spit", coating=["venom", "organic"], stage="M")
t("kraken_tooth", tip=["aquatic", "jagged", "sharp"], stage="M")
t("lava_crab_claw", tip=["fiery", "heat_resistant"], stage="M")
t("lost_tentacle", binding=["flexible", "reach"], cord=["flexible", "aquatic"], stage="M")
t("magebloom_fiber", main=["sc:spellbound", "sc:mana_boost", "organic"], binding=["sc:spell_damage", "flexible"],
  grip=["sc:spell_damage"], lining=["sc:mana_regen"], cord=["flexible"], stage="M")
t("monarch_scale", coating=["bastion", "hard", "brilliant"], stage="M")
t("naga_fang", tip=["sharp", "venom-1"], stage="M")
# 0.17: Supplementaries
t("supplementaries_flax", binding=["flexible"], cord=["flexible"], stage="E")
# 0.17: Avaritia
t("crystal_matrix", main=["lustrous", "refractive", "hard", "sc:overreach"], stage="X")
t("neutronium", main=["heavy", "crushing", "sturdy", "sc:dense"], stage="X")
t("infinity", main=["sc:unbreakable", "sc:infinity_edge", "mighty", "renew", "sc:collapsing_star", "sc:overreach"],
  stage="X")
t("blaze_cube", tip=["fiery", "heat_resistant", "sc:searing"], stage="L")
t("endest_pearl", tip=["sc:endest_warp", "reach", "sc:warp_strike"], setting=["void_ward", "reach"], stage="L")
t("diamond_lattice", tip=["lustrous", "hard"], coating=["lustrous", "hard", "bastion"], stage="L")
t("infinity_catalyst", coating=["mighty", "renew", "bastion"], stage="X")
# 0.17: Mowzie's Mobs, Book of Dragons, Randomium, Flux Networks, Solar Flux Reborn
t("ice_crystal", tip=["sc:frostmaws_wrath", "sc:deep_freeze", "chilled"], stage="L")
t("luminous_jelly", binding=["sc:bioluminescent", "flexible", "sc:fluorescent"], lining=["sc:bioluminescent", "flexible"], stage="M")
t("elokosa_paw", tip=["sc:elokosa_hunt", "jagged", "sc:lunar_fury"], stage="M")
t("bluff_rod", rod=["flexible", "sturdy"], stage="M")
t("terrible_terror_scale", coating=["light", "fiery"], stage="E")
t("hobgobbler_scale", coating=["lucky", "flexible"], stage="E")
t("gronckle_scale", coating=["sturdy", "heat_resistant", "hard"], stage="M")
t("deadly_nadder_scale", coating=["jagged", "fiery", "brilliant"], stage="M")
t("speed_stinger_scale", coating=["sc:paralytic_venom", "light"], stage="M")
t("whispering_death_scale", coating=["crushing", "hard", "sturdy"], stage="M")
t("hideous_zippleback_scale", coating=["venom", "ignite"], stage="M")
t("monstrous_nightmare_scale", coating=["flame_ward", "fiery", "fireproof"], stage="L")
t("skrill_scale", coating=["sc:static_charge", "accelerate", "light"], stage="L")
t("night_fury_scale", coating=["kitty_vision", "light", "fiery"], stage="L")
# the Light Fury cloaks itself in light: bright scales (Radiant) that hide it (Shade)
t("light_fury_scale", coating=["light", "sc:radiant", "sc:shade"], stage="L")
t("fireproof_scalemail", lining=["flame_ward", "heat_resistant"], coating=["fireproof", "flame_ward", "heat_resistant"], stage="L")
t("flux_dust", tip=["accelerate", "sc:static_charge"], stage="M")
t("basic_photovoltaic_cell", tip=["sc:solar_cell"], coating=["sc:solar_cell", "light"], stage="E")
t("photovoltaic_cell", tip=["sc:solar_cell"], coating=["sc:solar_cell", "light"], stage="M")
t("elite_photovoltaic_cell", tip=["sc:solar_cell"], coating=["sc:solar_cell", "light"], stage="L")
t("gronckle_iron", main=["sc:gronckle_forged", "sturdy", "light", "malleable", "sc:steadfast"], stage="M")
t("randomium", main=["lucky", "sc:chaos_strike", "fortunate"], stage="M")
t("nightmare_scale", coating=["cursed", "void_ward", "kitty_vision"], stage="M")
t("ravager_hide", grip=["flexible", "sc:knockback"], lining=["bastion", "flexible"], binding=["flexible", "sc:ravager"], stage="M")
t("sea_serpent_scale", coating=["swift_swim", "aquatic", "turtle"], grip=["sc:serpent_skin", "sturdy"], stage="M")
t("shiny_scale", coating=["sc:mirrored", "aquatic", "brilliant"], stage="M")
t("soulscale", coating=["holy", "light"], stage="M")
t("soulwoven_silk", binding=["holy", "flexible"], grip=["flexible", "holy"], stage="M")
t("straddlite", coating=["organic", "crackler", "heat_resistant"], stage="M")
t("troll_leather", grip=["flexible", "hard"], lining=["sturdy", "bastion"], binding=["flexible", "hard"], stage="M")
t("werewolf_fur", grip=["jagged", "flexible"], lining=["flexible", "moonwalker", "sc:beastmaster"], stage="M")
t("zeith_fur", grip=["flexible", "snow_walker"], lining=["snow_walker", "flexible", "bastion"], stage="M")
t("great_naga_scale", coating=["sc:lich_bane", "sturdy", "bastion", "aquatic"], grip=["sc:lich_bane", "sturdy"], stage="M")

# --- late and endgame
t("ichor_cloth", grip=["sc:unbreakable", "flexible"], lining=["sc:unbreakable", "light", "flexible"], binding=["sc:unbreakable", "flexible"], stage="L")
t("ichorcloth_rod", rod=["sc:unbreakable", "light"], stage="L")
t("mimicream", coating=["synergistic"], stage="L")
t("chaos_shard", coating=["void_ward", "mighty-1", "accelerate-1"], tip=["mighty", "jagged", "sc:chaos_strike"], stage="X")
t("ender_dragon_scale", coating=["void_ward", "fireproof", "bastion", "flame_ward"], stage="L")
t("ender_dragonbone", rod=["flexible", "fireproof", "sturdy"], stage="L")
t("heart_of_the_sea", setting=["swift_swim", "sc:tidal", "aquatic"], stage="L")
t("ignitium", coating=["fiery", "heat_resistant", "flame_ward"], stage="L")
t("monsterous_horn", coating=["hard", "sc:knockback", "bastion"], stage="L")
t("nether_star", setting=["mighty", "sc:harbingers_bane", "cure_wither"], tip=["sc:withering", "mighty-1"], stage="L")
t("netherite_rod", rod=["sturdy", "heat_resistant"], stage="L")
t("void_worm", coating=["void_ward", "adamant", "sc:end_ward-1"], rod=["hard", "void_ward"], stage="L")
t("witherite", coating=["heavy", "sc:withering", "bastion", "cure_wither"], stage="L")
t("adaminite_fabric", grip=["flexible", "renew"], lining=["flexible", "renew", "adamant-1"], binding=["flexible", "renew"], stage="X")
t("mithminite_fabric", grip=["flexible", "renew-1"], lining=["flexible", "stellar-1"], binding=["flexible", "renew-1"], stage="X")
t("mithminite_handle", rod=["stellar", "renew-1"], stage="X")

# ======================================================================= 0.11: boss drops and the pack rescan
# --- metals
t("buddysteel", main=["sc:bonded", "lucky", "malleable", "gold_digger"])
t("unstable_ingot", main=["jagged", "accelerate", "brittle", "sc:chaotic_overload-1", "sc:chaos_strike"])
t("perfect_buddysteel", main=["sc:trophy_hunter", "lucky", "fortunate", "brilliant", "gold_digger", "sc:lucky_strike"])
t("bedrockium", main=["heavy", "adamant", "bastion", "sturdy", "crushing"])
# --- early parts
t("cuttlebone", rod=["light", "aquatic"], stage="E")
t("crab_shell", coating=["aquatic", "sturdy"], stage="E")
t("shark_tooth", tip=["jagged", "aquatic"], stage="E")
t("crab_claw", tip=["crushing", "aquatic"], stage="E")
t("lionfish_spike", tip=["venom", "aquatic"], stage="E")
# --- mid parts
t("witherbone", rod=["sc:withering", "cure_wither", "flexible"], stage="M")
t("werewolf_bone", rod=["sc:lunar_fury", "flexible", "jagged-1"], stage="M")
t("deathworm_chitin", coating=["sturdy", "heat_resistant", "sc:burrower"], stage="M")
t("amethyst_crab_shell", coating=["refractive", "bastion", "aquatic"], stage="M")
t("crystallized_coral", coating=["aquatic", "sturdy", "lustrous"], stage="M")
t("armor_shard", coating=["sc:armor_breaker", "sturdy", "bastion", "sc:ghast_bane"], stage="M")
t("insect_chitin", coating=["sturdy", "bastion", "organic"], stage="M")
t("sea_serpent_fang", tip=["sc:serpent_skin", "aquatic", "jagged"], stage="M")
t("chitin_claw", tip=["crushing", "aquatic", "sharp"], stage="M")
t("void_jaw", tip=["sc:void_edge", "jagged", "void_ward"], stage="M")
t("borer_essence", tip=["chipping", "crushing"], stage="M")
t("wilden_horn", tip=["sc:spell_damage", "sharp"], stage="M")
t("dark_spike", tip=["cursed", "jagged", "sc:wicked", "sc:grievous_wounds"], stage="M")
t("siren_tear", setting=["sc:siren_ward", "sc:tidal", "swift_swim"], stage="M")
t("cockatrice_eye", tip=["sc:crippling", "jagged"], setting=["kitty_vision", "sc:steadfast"], stage="M")
t("lacrima", setting=["sc:tidal", "aquatic", "swift_swim"], stage="M")
t("exanimate_essence", tip=["sc:hydra_bane", "cursed"], setting=["sc:steadfast", "cursed"], stage="M")
# --- late parts: dragons and the big bosses
t("dragonbone", rod=["flexible", "sturdy", "hard", "fireproof"], stage="L")
t("blazing_bone", rod=["fireproof", "heat_resistant", "flexible"], stage="L")
t("fire_dragonscale", coating=["sc:fire_dragonscale", "flame_ward", "heat_resistant", "bastion"], stage="L")
t("ice_dragonscale", coating=["sc:ice_dragonscale", "snow_walker", "bastion", "chilled"], stage="L")
t("lightning_dragonscale", coating=["sc:lightning_dragonscale", "bastion", "light", "sc:crippling"], stage="L")
t("essence_of_the_storm", coating=["sc:stormcaller", "sc:insulated", "light", "aquatic"], stage="L")
t("fiery_blood", coating=["fiery", "flame_ward", "renew", "heat_resistant", "sc:armor_breaker"], stage="L")
t("hydra_fang", tip=["venom", "jagged", "sharp", "sc:grievous_wounds"], stage="L")
t("dread_shard", tip=["sc:dread", "cursed", "jagged", "chilled"], stage="L")
t("dying_ember", tip=["fiery", "heat_resistant", "sc:magma_bite"], stage="L")
t("hercules_horn", tip=["crushing", "sc:heavy_blow", "hard"], stage="L")
t("void_core", coating=["sc:void_rift=1", "void_ward", "sc:chant_ward"], setting=["sc:shade", "sc:steadfast"], stage="L")
t("lava_power_cell", setting=["sc:overclocked", "sc:fiery_forge"], stage="L")
t("fiery_tears", tip=["sc:ghast_bane", "fiery"], setting=["sc:fiery_forge", "sc:thermocouple"], stage="L")

# ======================================================================= 0.14: popular mods
# --- The Aether
t("zanite", setting=["sc:swiftness", "lucky"], main=["sc:zanite_edge", "lustrous", "light"], stage="E")
t("ambrosium", setting=["sc:ambrosial", "sc:hibernate"], stage="E")
t("aerogel", coating=["sc:unyielding", "light", "sc:skyborn"], stage="M")
t("gravitite", main=["sc:gravitite_pulse", "sc:skyborn", "light", "moonwalker"], stage="M")
# --- The Undergarden
t("cloggrum", main=["sturdy", "heavy", "malleable"], stage="E")
t("froststeel", main=["sc:crippling", "chilled", "snow_walker", "sc:frostproof", "sc:deep_freeze"], stage="E")
t("regalium", main=["sc:regal_luster", "brilliant", "gold_digger", "sc:lucky_strike"], stage="E")
t("utherium", setting=["sc:steadfast", "mighty"], main=["sc:utheric", "sharp", "lustrous"], stage="M")
t("forgotten_metal", main=["sc:forgotten_wrath", "sc:utheric", "hard", "ancient"], stage="L")
# --- Botania
t("livingwood_twig", rod=["organic", "flexible", "sc:mana_mend"], stage="E")
t("mana_string", binding=["sc:mana_mend", "flexible"], cord=["flexible"], stage="E")
t("manasteel", main=["sc:mana_mend", "malleable", "lustrous"], stage="E")
t("dreamwood_twig", rod=["sc:mana_mend", "flexible", "light"], stage="M")
t("manaweave_cloth", grip=["sc:mana_mend", "flexible"], lining=["sc:mana_mend", "flexible", "sc:chant_ward"], binding=["sc:mana_mend", "flexible"], stage="M")
t("pixie_dust", coating=["sc:pixie_grace", "lucky"], setting=["lucky", "sc:sky_walker"], stage="M")
t("elementium", main=["sc:mana_mend", "sc:pixie_grace", "light", "lucky"], stage="M")
t("mana_diamond", setting=["sc:ward_shell", "lucky"], main=["sc:mana_mend", "lustrous", "brilliant"], stage="M")
t("terrasteel", main=["sc:mana_mend", "renew", "mighty", "sc:gaia_bane"], stage="L")
t("dragonstone", main=["sc:mana_mend", "brilliant", "refractive", "mighty"], stage="L")
t("gaia_spirit", tip=["sc:gaia_bane", "mighty"], setting=["mighty", "sc:ward_shell"], stage="L")
t("gaia", main=["sc:second_wind", "sc:mana_mend", "sc:gaia_bane", "mighty", "renew", "magnetic"], stage="L")
# --- Embers
t("ember_crystal", tip=["sc:emberforged", "fiery"], setting=["sc:fiery_forge", "sc:searing"], stage="M")
t("ashen_fabric", grip=["heat_resistant", "flexible"], lining=["sc:ashen_ward", "heat_resistant"], binding=["heat_resistant", "flexible"], stage="M")
t("dawnstone", main=["sc:emberforged", "heat_resistant", "flame_ward", "malleable"], stage="M")
t("dwarven_mithril", main=["hard", "sturdy", "sc:ashen_ward", "magnetic"], stage="M")
t("inflictor_gem", coating=["sc:inflictor", "bastion"], setting=["bastion", "sc:ward_shell"], stage="L")
# --- Iron's Spells 'n Spellbooks
t("arcane_essence", setting=["sc:mana_well", "sc:arcane_focus"], stage="E")
t("arcane_ingot", main=["sc:arcane_focus", "sc:mana_well", "lustrous", "sc:experience_mend"], stage="M")
t("magic_cloth", grip=["sc:arcane_focus", "flexible"], lining=["sc:mana_well", "flexible"], binding=["sc:arcane_focus", "flexible"], stage="M")
t("frozen_bone", rod=["sc:cryomancy", "chilled", "flexible"], stage="M")
t("icy_fang", tip=["sc:cryomancy", "chilled", "sc:crippling", "sc:deep_freeze"], stage="M")
t("permafrost_shard", coating=["sc:cryomancy", "snow_walker", "sc:frostproof", "sc:deep_freeze"], stage="M")
t("mithril", main=["sc:swift_casting", "sc:mana_well", "light", "sc:arcane_focus"], stage="M")
t("mithril_weave", binding=["sc:swift_casting", "flexible"], cord=["flexible", "sc:arcane_focus"], grip=["sc:swift_casting", "flexible"], stage="L")
t("pyrium", main=["sc:pyromancy", "fiery", "flame_ward", "heat_resistant"], stage="L")
t("cinder_essence", setting=["sc:pyromancy", "sc:fiery_forge"], stage="L")
t("energized_core", setting=["sc:stormcasting", "sc:swiftness"], stage="L")
t("divine_soulshard", setting=["sc:divinity", "cure_wither"], stage="L")
t("phylactery_shard", setting=["sc:blood_pact", "sc:evoker", "cursed"], stage="L")
# --- Apotheosis
t("gem_dust", setting=["sc:keen_edge", "lucky"], stage="M")
t("timeworn_fabric", grip=["sc:quickdraw", "flexible", "sc:capturing"], lining=["sc:evasive", "flexible"], binding=["sc:capturing", "flexible"], stage="M")
# --- Deeper and Darker
t("sculk_bone", rod=["sc:echo_sense", "flexible", "kitty_vision"], stage="M")
t("resonarium", coating=["sc:echo_sense", "bastion", "sc:sculk_bane"], stage="M")
t("sculk_jaw", tip=["sc:sculk_bane", "jagged", "sc:soul_harvest"], stage="M")
t("warden_carapace", coating=["sc:wardens_resolve", "adamant", "bastion", "sc:echo_sense"], stage="L")
t("soul_crystal", setting=["kitty_vision", "sc:ward_shell"], tip=["sc:soul_leech", "sc:soul_harvest"], stage="L")
t("reinforced_echo_shard", tip=["sc:sculk_bane", "sc:armor_breaker", "sharp"], stage="L")
# --- The Bumblezone
t("honey_crystal", coating=["sc:sticky_honey", "organic", "sc:hive_ambassador"], stage="E")
t("bee_stinger", tip=["venom", "sc:sticky_honey"], stage="E")
t("glistering_honey_crystal", setting=["sc:hive_ambassador", "sc:beenergized"], stage="M")
t("essence_of_the_bees", setting=["sc:beenergized", "sc:hive_ambassador", "lucky"], stage="L")
# --- Oritech and Industrial Foregoing
t("energite", main=["sc:energite_cell", "accelerate", "lustrous"], stage="M")
t("fluxite", setting=["sc:swiftness", "sc:frenzy"], main=["sc:flux_capacitor", "accelerate", "brittle"], stage="M")
t("pink_slime", main=["sc:slime_bounce", "flexible", "bounce"], stage="M")
t("carbon_fibre", binding=["light", "flexible"], cord=["light", "flexible"], stage="M")
t("adamant", main=["sc:energite_cell", "adamant", "hard", "bastion", "sc:steadfast"], stage="L")
t("duratium", main=["sc:second_wind", "sturdy", "bastion", "adamant", "heavy"], stage="L")
t("prometheum", main=["sc:overclocked", "accelerate", "fiery", "heat_resistant"], stage="L")
t("overcharged_crystal", setting=["sc:overclocked", "sc:frenzy"], stage="L")
# --- Mekanism and Create
t("infused_alloy", coating=["accelerate", "malleable"], stage="E")
t("reinforced_alloy", coating=["sturdy", "hard", "accelerate"], stage="M")
t("atomic_alloy", coating=["hard", "adamant", "sturdy", "accelerate"], stage="L")
t("teleportation_core", setting=["sc:overreach", "sc:sky_walker"], stage="L")
t("rose_quartz", coating=["refractive", "lustrous"], setting=["lucky", "sc:gilded"], stage="M")
# --- Ars Nouveau essences (settings)
t("fire_essence", setting=["sc:fiery_forge", "mighty"], stage="M")
t("water_essence", setting=["swift_swim", "sc:tidal"], stage="M")
t("earth_essence", setting=["bastion", "sc:rooted"], stage="M")
t("air_essence", setting=["moonwalker", "sc:sky_walker"], stage="M")
t("abjuration_essence", setting=["bastion", "cure_poison"], stage="M")
t("conjuration_essence", setting=["sc:spell_damage", "lucky"], stage="M")
t("manipulation_essence", setting=["reach", "sc:frenzy"], stage="M")

# --- ring settings for gems whose main traits only work on tools or armor


# ======================================================================= Crossroads alloys (alloy_defs.py)
# An alloy's stage is its strongest parent's (traits.stage_of), so none is set here
t("spirit_steel", main=["sc:soulbound", "sturdy", "cursed", "bastion"])
t("arcane_conduit", main=["lustrous", "accelerate", "renew"])
t("starlit_fluix", main=["stellar", "refractive", "lustrous"])
t("sanctified_gold", main=["sc:trophy_hunter", "holy", "brilliant", "lucky"])
t("frostforged_steel", main=["sc:dragon_strike_ice", "chilled", "adamant"])
t("voidcursed_metal", main=["sc:soulbound", "void_ward"])
t("draconic_matter", main=["magnetic", "hard", "mighty"])
t("hellforged_steel", main=["sc:dragon_strike_fire", "sc:inferno_shell", "fiery", "flame_ward", "magmatic"])
t("stormcharged_steel", main=["sc:dragon_strike_lightning", "sc:stormcaller", "accelerate", "sc:insulated", "jagged"])
t("eclipsed_starmetal", main=["stellar", "renew", "accelerate", "sc:eclipse", "void_ward"])
t("abyssal_bedrockium", main=["heavy", "adamant", "ancient", "bastion", "crushing"])
t("awakened_red_matter", main=["mighty", "magnetic", "flame_ward"])
t("elvenguard_steel", main=["sc:mana_mend", "adamant", "mighty", "bastion"])
t("skyborne_mithril", main=["sc:skyborn", "sc:swift_casting", "sc:mana_well", "light", "moonwalker"])
t("sunforged_pyrium", main=["sc:emberforged", "sc:pyromancy", "fiery", "flame_ward", "heat_resistant", "malleable"])
t("manaforged_draconium", main=["sc:mana_mend", "magnetic", "hard", "lustrous", "malleable"])
t("overcharged_allthemodium", main=["sc:unbreakable", "sc:flux_capacitor", "accelerate", "crushing", "flame_ward"])
t("ironclad_composite", main=["sc:bonded", "sturdy", "magnetic", "bastion"])
t("wraithbound_iesnium", main=["sc:soulbound", "sc:weakening", "void_ward", "cursed"])
t("dreamstar_zeiton", main=["stellar", "moonwalker", "kitty_vision", "accelerate"])
t("resonant_conductium", main=["sc:flux_capacitor", "accelerate", "light", "lustrous", "refractive", "magnetic"])
t("endbound_alloy", main=["sc:recall", "void_ward", "reach"])
# Epic Knights' steel alloys: armor breaking, like its armor-piercing weapons
t("templar_steel", main=["sc:armor_breaker", "holy", "adamant", "sturdy"])
t("sherwood_steel", main=["sc:armor_breaker", "renew", "light", "sturdy"])
t("dragonslayer_steel", main=["sc:armor_breaker", "flame_ward", "mighty", "adamant"])
t("bloomsteel", main=["sc:mana_mend", "sc:replant", "sc:bountiful_harvest", "organic", "fortunate", "flexible"])
t("aurelian_thaumium", main=["holy", "lustrous", "brilliant"])
t("cinderforged_steel", main=["fiery", "flame_ward", "hard", "sturdy", "malleable"])
t("phantom_voidmetal", main=["void_ward", "moonwalker", "jagged"])
t("neutronic_draconium", main=["sc:unbreakable", "sc:dense", "mighty", "crushing"])
t("eternium", main=["sc:unbreakable", "sc:infinity_edge", "sc:collapsing_star", "sc:overreach", "mighty", "crushing"])
t("quartzsteel", main=["sc:wrench", "sc:knockback", "refractive", "malleable"])
t("skyborn_manasteel", main=["sc:mana_mend", "sc:zanite_edge", "lustrous", "light", "malleable"])
t("elven_fluix", main=["sc:mana_mend", "sc:pixie_grace", "refractive", "accelerate", "lucky"])
t("knightly_mithril", main=["sc:swift_casting", "sc:mana_well", "adamant", "light"])
t("supreme_allthemodium", main=["sc:unbreakable", "sc:replant", "fortunate", "lucky", "crushing"])
t("draconic_vibranium", main=["sc:unbreakable", "crushing", "magnetic"])

# 0.27 alloys
t("hearthfire_cinnabar", main=["sc:blazing_charge", "sc:quicksilver", "fiery", "heat_resistant", "lustrous"])
t("frostpulse_steel", main=["sc:crippling", "sc:pulse", "chilled", "accelerate", "snow_walker"])
t("chrono_gold", main=["sc:artron_spark", "sc:time_warp", "accelerate", "brilliant", "gold_digger"])
t("moonsilver", main=["sc:undead_bane", "sc:sky_walker", "holy", "lustrous", "moonwalker"])
t("ambergild", main=["sc:soul_reaping", "sc:ordo_seal", "holy", "brilliant", "light"])
t("shadowquartz_copper", main=["sc:conductive", "sc:dark_edge", "refractive", "jagged", "malleable"])
t("sourcesalt", main=["sc:source_attuned", "sc:polished", "sc:mana_regen", "lucky", "lustrous"])
t("fortune_crystal", main=["sc:prosperous", "sc:starlight_lens", "lucky+1", "fortunate", "stellar"])
t("arc_chrome", main=["sc:polished", "sc:crippling", "hard", "accelerate", "lustrous"])
t("umbral_arcanite", main=["sc:blood_thirst", "sc:aureal_focus", "void_ward", "brilliant", "lucky"])
t("crimson_wyrmstone", main=["sc:fiery_forge", "sc:restonia", "fiery", "heat_resistant", "accelerate"])
t("hellbound_obsidian", main=["sc:unyielding", "sc:fiery_forge", "sturdy", "fiery", "flame_ward", "heat_resistant"])
t("soulgilt", main=["sc:earthen_resonance", "sc:spirit_bond", "gold_digger", "holy", "ancient"])
t("celestial_concord", main=["sc:constellation", "sc:sky_walker", "stellar", "lustrous", "light"])
t("runeforged_mithril", main=["sc:ashen_ward", "sc:arcane_focus", "sc:mana_well", "hard", "sturdy", "magnetic"])
t("shadow_utherium", main=["sc:utheric", "sc:shade", "sharp", "jagged", "kitty_vision"])
t("chaos_slimesteel", main=["sc:slime_bounce", "sc:chaos_strike", "flexible", "lucky", "bounce"])
t("mana_iridium", main=["sc:dense", "sc:mana_mend", "sc:radiation_shield", "hard", "brilliant"])
t("spirit_dynamo", main=["sc:energite_cell", "sc:spirited", "accelerate", "light", "lustrous"])
t("vortex_steel", main=["sc:temporal_guard", "sc:emc_condensing", "accelerate", "sturdy", "imperial"])
t("elder_gaiasteel", main=["sc:forgotten_wrath", "sc:gaia_bane", "sc:second_wind", "mighty", "renew", "ancient"])
t("primordial_ichorium", main=["sc:primal_aspects", "sc:ichor_flow", "renew", "mighty", "stellar"])
t("collapsar_steel", main=["sc:collapsing_star", "sc:second_wind", "crushing", "bastion", "adamant", "hard"])
t("nitroflame_dragonsteel", main=["sc:nitro", "sc:dragonfire", "sc:dragon_strike_fire", "fiery", "flame_ward", "accelerate"])
t("umbral_mithminite", main=["sc:void_edge", "sc:primal_surge", "sc:aureal_drain", "void_ward", "renew", "hard"])
t("imperial_perfection", main=["sc:essence_harvest", "sc:trophy_hunter", "sc:lucky_strike", "fortunate", "lucky", "brilliant"])
t("wyrmheart_gobber", main=["sc:chant_ward", "sc:fiery_forge", "heat_resistant", "stellar", "bastion", "flame_ward"])
t("prescient_emerald", main=["sc:foresight", "sc:plunderer", "lucky", "imperial", "reach"])
t("chaotic_violet_matter", main=["sc:chaotic_overload", "sc:energy_core", "sc:matter_mastery", "mighty", "jagged"])
t("matrix_unobtainium", main=["sc:unbreakable", "sc:worldbreaker", "sc:overreach", "crushing", "refractive", "void_ward"])
# 0.31 alloys
t("gearwright_alloy", main=["sc:wrench", "sc:knockback", "hard", "magnetic"])
t("sanctum_silver", main=["holy+1", "lustrous", "renew"])
t("solar_ember", main=["sc:blazing_charge", "fiery", "flame_ward", "heat_resistant", "brilliant"])
t("frostcircuit_steel", main=["sc:crippling", "sc:deep_freeze", "chilled", "accelerate", "refractive"])
t("mossbound_iron", main=["sc:bonded", "sc:mana_mend", "lucky", "fortunate", "sturdy"])
t("skyglass", main=["sc:zanite_edge", "stellar", "moonwalker", "light", "refractive"])
t("grimsteel", main=["sc:soulbound", "sc:withering", "void_ward", "jagged"])
t("quadrivium_gold", main=["sc:spellbound", "sc:mana_regen", "holy", "lucky"])
t("pulse_quartz_copper", main=["sc:conductive", "accelerate", "refractive", "malleable", "lustrous"])
t("bulwark_steel", main=["sc:bonded", "hard", "sturdy", "bastion"])
t("runic_starsteel", main=["sc:swift_casting", "sc:mana_well", "sc:mana_mend", "stellar", "lustrous", "light"])
t("netherveil_steel", stage="M", main=["sc:weakening", "void_ward", "jagged"])
t("quantum_iridite", main=["sc:energite_cell", "sc:radiation_shield", "accelerate", "hard", "sturdy"])
t("infernal_dawnsteel", main=["sc:emberforged", "fiery", "heat_resistant", "flame_ward", "malleable"])
t("verdant_knightsteel", main=["sc:replant", "sc:pixie_grace", "adamant", "organic", "lucky"])
t("zephyr_celestium", main=["sc:gravitite_pulse", "sc:skyborn", "light", "moonwalker", "flutter"])
t("dreadbastion_alloy", main=["sc:weakening", "ancient", "hard", "bastion"])
t("prismatic_chaos", main=["sc:chaos_strike", "lucky", "fortunate", "refractive", "stellar"])
t("spellwoven_zeiton", main=["sc:arcane_focus", "sc:mana_well", "sc:spellbound", "sc:experience_mend", "accelerate"])
t("bouncing_gildsteel", main=["sc:slime_bounce", "bounce", "gold_digger", "imperial", "lucky"])
t("stormbloom_dragonsteel", main=["sc:dragon_strike_lightning", "sc:mana_mend", "sc:gaia_bane", "accelerate", "magnetic"])
t("glacial_gaiasteel", main=["sc:dragon_strike_ice", "sc:second_wind", "sc:gaia_bane", "chilled", "snow_walker"])
t("umbral_eclipse", main=["void_ward", "renew", "moonwalker", "kitty_vision"])
t("event_horizon_alloy", main=["sc:second_wind", "sc:radiation_shield", "sc:dense", "crushing", "adamant", "bastion", "sturdy"])
t("wyrmflame_draconium", main=["sc:pyromancy", "magnetic", "fiery", "flame_ward"])
t("ichorglass_matrix", main=["sc:overreach", "sc:ichor_flow", "mighty", "renew", "refractive", "stellar"])
t("bountiful_insanite", main=["sc:replant", "sc:trophy_hunter", "sc:lucky_strike", "fortunate", "lucky", "imperial"])
t("doomforged_matter", main=["sc:unbreakable", "sc:soulbound", "sc:withering", "sc:forgotten_wrath"])
t("starborn_vibranium", main=["sc:unbreakable", "light", "void_ward", "stellar"])
t("chaosforged_allthemodium", main=["sc:unbreakable", "sc:energy_core", "mighty", "crushing"])

t("sovereign_alloy", main=["sc:unbreakable", "sc:replant", "fortunate", "crushing"])

# Not listed: the feathers (amphithere, emu, roadrunner, stymphalian) and twisting and weeping vines keep their
# signature or the trait they were ported with.

# Unbreakable ("sc:unbreakable") goes on materials whose own tools never lose durability in their mod: ProjectE's
# Dark and Red Matter, End Gobber, Allthemodium, Vibranium,
# Unobtainium and their alloys, and Thaumaturge Tinkers' ichor (Kami) gear. Coatings of those materials carry it.
# Draconic Evolution and Draconic Additions materials don't get it: their tools run on energy, so their energy traits
# (Energy Core, Shield Capacitor; Chaos Heart also gets Energy Core) stand in for durability instead.

# 0.18: materials from the supported-mod check (tools/compat_018.py)
import compat_018  # noqa: E402

for _mid, _stage, _parts in compat_018.sets():
    t(_mid, stage=_stage, **_parts)
for _mid, _stage, _parts in compat_018.MAIN_SETS:
    t(_mid, stage=_stage, **_parts) if _stage else t(_mid, **_parts)
for _mid, _name, _color, _tier, _base in compat_018.EMPOWERED:
    t(_mid, **S[_base])

# 0.35 (tools/compat_035.py)
import compat_035  # noqa: E402

for _mid, _stage, _parts in compat_035.sets():
    t(_mid, stage=_stage, **_parts)
for _mid, _parts in compat_035.MAIN_SETS:
    t(_mid, **_parts)

# Signature traits that are strong per level: capped below their stage level.
# Dodge stacks on all four armor pieces, so 2 levels already give a 20% (Foresight) or 16% (Void Rift) chance.
SIGNATURE_CAP = {"foresight": 2, "void_rift": 2}
