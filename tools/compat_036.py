"""0.36: Born in Chaos and Aquaculture 2, plus more of Quark, Supplementaries and Vanilla Backport. 0.37: the
LOKOpack audit (Farmer's Delight, Miner's, My Nether's and Twilight Delight, Spawn, Thaumaturge Tinkers, Dragons of
Berk's Belzium) and Antarchy 2.6's Antzilla.

Part materials use the same stat steps as compat_018.py / compat_035.py (by stage). The new metals (Dark Metal,
Neptunium and Belzium) are in group5.py and go through add_metals.py's tier ladder like every other metal. Item ids and colors
come from the mods' jars.
"""

BIC = "born_in_chaos_v1"

# id: (name, color, categories, items, stage, {part: [traits]})
P = {
    # ---- Born in Chaos: bones, claws and shells from its monsters, and its dark metal plate
    "bone_handle": ("Bone Handle", 0xFF8C8A80, ["organic", "basic"], [f"{BIC}:bone_handle"], "E",
                    {"rod": ["flexible", "sturdy"]}),
    "dark_rod": ("Dark Rod", 0xFF2A2A33, ["metal", "intermediate"], [f"{BIC}:dark_rod"], "M",
                 {"rod": ["sc:dark_edge", "sturdy"]}),
    "fused_bone": ("Fused Bone", 0xFFAAA38B, ["organic", "intermediate"], [f"{BIC}:fused_bone"], "M",
                   {"rod": ["hard", "flexible"]}),
    "lifestealer_bone": ("Lifestealer Bone", 0xFF3A4046, ["organic", "advanced"], [f"{BIC}:lifestealer_bone"], "L",
                         {"rod": ["sc:soul_leech", "flexible"]}),
    "spider_mandible": ("Spider Mandible", 0xFF3A4246, ["organic", "intermediate"], [f"{BIC}:spider_mandible"], "M",
                        {"tip": ["venom", "sc:venomous"]}),
    "nightmare_claw": ("Nightmare Claw", 0xFF3A2E48, ["organic", "advanced"], [f"{BIC}:nightmare_claw"], "L",
                       {"tip": ["jagged", "sc:grievous_wounds"]}),
    "hound_leader_fang": ("Fang of the Hound Leader", 0xFF8599A7, ["organic", "advanced"],
                          [f"{BIC}:fangofthe_hound_leader"], "L", {"tip": ["sharp", "sc:frenzy"]}),
    "krampus_horn": ("Krampus Horn", 0xFF660E29, ["organic", "advanced"], [f"{BIC}:krampus_horn"], "L",
                     {"tip": ["crushing", "chilled"]}),
    "termite_shard": ("Diamond Termite Shard", 0xFF2ABAB1, ["gem", "intermediate"], [f"{BIC}:diamond_termite_shard"],
                      "M", {"tip": ["lustrous", "chipping"]}),
    "infernal_ember": ("Smoldering Infernal Ember", 0xFF4A9A30, ["gem", "advanced"],
                       [f"{BIC}:smoldering_infernal_ember"], "L", {"tip": ["fiery", "sc:searing"]}),
    "spiny_shell": ("Spiny Shell", 0xFF728896, ["organic", "intermediate"], [f"{BIC}:spiny_shell"], "M",
                    {"coating": ["sc:spiked", "sturdy"]}),
    "dark_metal_plate": ("Dark Metal Armor Plate", 0xFF433C4B, ["metal", "advanced"],
                         [f"{BIC}:armor_plate_from_dark_metal"], "M", {"coating": ["hard", "sc:dread"]}),
    "phantom_powder": ("Phantom Powder", 0xFF7D5EA7, ["organic", "intermediate"], [f"{BIC}:phantom_powder"], "M",
                       {"coating": ["light", "moonwalker"]}),
    "monster_skin": ("Monster Skin", 0xFF4D4558, ["organic", "cloth", "intermediate"], [f"{BIC}:monster_skin"], "M",
                     {"binding": ["flexible", "sc:dread"], "grip": ["flexible", "sc:frenzy"], "lining": ["flexible", "bastion"]}),
    "seed_of_chaos": ("Seed of Chaos", 0xFF820823, ["gem", "advanced"], [f"{BIC}:seedof_chaos"], "L",
                      {"setting": ["mighty", "cursed"]}),
    "bone_heart": ("Bone Heart", 0xFF9B9275, ["organic", "advanced"], [f"{BIC}:bone_heart"], "M",
                   {"setting": ["cure_wither", "bastion"]}),
    "ethereal_spirit": ("Ethereal Spirit", 0xFF9A5A6A, ["organic", "advanced"], [f"{BIC}:ethereal_spirit"], "M",
                        {"setting": ["moonwalker", "sc:shade"]}),
    "gadfly_eye": ("Bloody Gadfly Eye", 0xFF800C1E, ["organic", "intermediate"], [f"{BIC}:bloody_gadfly_eye"], "M",
                   {"setting": ["kitty_vision", "mighty"]}),
    "glutton_fish_eye": ("Glutton Fish Eye", 0xFFA9C3C3, ["organic", "intermediate"], [f"{BIC}:sea_terror_eye"], "M",
                         {"setting": ["swift_swim", "kitty_vision"]}),

    # ---- Aquaculture 2: driftwood, algae and its fishing hooks as barbed tips
    "driftwood": ("Driftwood", 0xFF83642E, ["organic", "wood", "basic"], ["aquaculture:driftwood"], "E",
                  {"rod": ["flexible", "aquatic"]}),
    "algae": ("Algae", 0xFF5C8030, ["organic", "fiber", "basic"], ["aquaculture:algae"], "E",
              {"binding": ["organic", "aquatic"], "cord": []}),
    "iron_hook": ("Iron Hook", 0xFF8A8A8A, ["metal", "basic"], ["aquaculture:iron_hook"], "E", {"tip": ["jagged"]}),
    "gold_hook": ("Gold Hook", 0xFFE0B030, ["metal", "basic"], ["aquaculture:gold_hook"], "E",
                  {"tip": ["jagged", "brilliant"]}),
    "redstone_hook": ("Redstone Hook", 0xFFB01A0A, ["metal", "basic"], ["aquaculture:redstone_hook"], "E",
                      {"tip": ["jagged", "accelerate"]}),
    "glowstone_hook": ("Glowstone Hook", 0xFFE0B050, ["metal", "basic"], ["aquaculture:glowstone_hook"], "E",
                       {"tip": ["jagged", "refractive"]}),
    "quartz_hook": ("Quartz Hook", 0xFFD8CCC0, ["gem", "basic"], ["aquaculture:quartz_hook"], "E",
                    {"tip": ["jagged", "sharp"]}),
    "diamond_hook": ("Diamond Hook", 0xFF4AD8C8, ["gem", "intermediate"], ["aquaculture:diamond_hook"], "M",
                     {"tip": ["jagged", "lustrous"]}),
    "heavy_hook": ("Heavy Hook", 0xFF686868, ["metal", "intermediate"], ["aquaculture:heavy_hook"], "M",
                   {"tip": ["crushing", "heavy"]}),
    "obsidian_hook": ("Obsidian Hook", 0xFF3A2A52, ["gem", "intermediate"],
                      ["aquaculture:obsidian_hook", "aquaculture:double_obsidian_hook"], "M",
                      {"tip": ["jagged", "sturdy"]}),
    "nether_star_hook": ("Nether Star Hook", 0xFFD8E0DA, ["gem", "endgame"], ["aquaculture:nether_star_hook"], "L",
                         {"tip": ["jagged", "mighty"]}),

    # ---- Quark
    "glass_shard": ("Glass Shard", 0xFF87B3B9, ["gem", "basic"], ["#quark:shards"], "E", {"tip": ["sharp", "brittle"]}),
    "moss_paste": ("Moss Paste", 0xFF5D722F, ["organic", "basic"], ["quark:moss_paste"], "E",
                   {"binding": ["organic", "flexible"]}),
    "bottled_cloud": ("Bottled Cloud", 0xFFC5D8EC, ["gem", "intermediate"], ["quark:bottled_cloud"], "M",
                      {"setting": ["moonwalker", "sc:aer_cap"]}),
    "crab_leg": ("Crab Leg", 0xFFB0191A, ["organic", "basic"], ["quark:crab_leg"], "E", {"rod": ["reach", "flexible"]}),

    # ---- Supplementaries
    "lumisene": ("Lumisene", 0xFFF0D890, ["organic", "intermediate"], ["supplementaries:lumisene_bottle"], "M",
                 {"coating": ["fiery", "lustrous"]}),
    "ash": ("Ash", 0xFF615B56, ["organic", "basic"], ["supplementaries:ash"], "E",
            {"lining": ["heat_resistant", "flame_ward"]}),

    # ---- Vanilla Backport (its items use the minecraft namespace, like the vanilla versions they backport)
    "resin": ("Resin", 0xFFDB5809, ["organic", "fiber", "basic"], ["#c:clumps/resin"], "E",
              {"binding": ["organic", "sturdy"], "cord": []}),
    "resin_brick": ("Resin Brick", 0xFFDB5A0B, ["organic", "basic"], ["#c:bricks/resin"], "E",
                    {"coating": ["hard", "sturdy"]}),
    # ---- LOKOpack audit (0.37): Farmer's Delight and its add-ons, Spawn, Thaumaturge Tinkers
    "canvas": ("Canvas", 0xFFA67F50, ["cloth", "basic"], ["farmersdelight:canvas"], "E",
               {"grip": ["flexible"], "lining": ["flexible"], "binding": ["flexible"]}),
    "straw": ("Straw", 0xFFB8903F, ["fiber", "basic"], ["farmersdelight:straw"], "E",
              {"binding": ["flexible"], "cord": []}),
    "bat_wing": ("Bat Wing", 0xFF372B19, ["organic", "basic"], ["minersdelight:bat_wing", "forbidden_arcanus:bat_wing", "actuallyadditions:bats_wing"], "E",
                 {"fletching": []}),
    "deer_antler": ("Deer Antler", 0xFF988D7D, ["organic", "intermediate"], ["twilightdelight:antler"], "E",
                    {"tip": ["sturdy", "sharp"]}),
    "phantom_bone": ("Phantom Bone", 0xFF584438, ["organic", "advanced"], ["twilightdelight:phantom_bone"], "L",
                     {"rod": ["sc:shade", "flexible"]}),
    "witchcraft_bone": ("Witchcraft Bone", 0xFF806550, ["organic", "advanced"], ["twilightdelight:witchcraft_bone"], "M",
                        {"rod": ["sc:dread", "sc:lich_bane"]}),
    "snail_shell": ("Snail Shell", 0xFF583C2D, ["organic", "basic"], ["spawn:snail_shell"], "E",
                    {"coating": ["sc:shell_up", "hard"]}),
    "big_snail_shell": ("Big Snail Shell", 0xFF6E4C38, ["organic", "intermediate"], ["spawn:big_snail_shell"], "M",
                        {"coating": ["sc:shell_up", "bastion"]}),
    "smokey_quartz": ("Smokey Quartz", 0xFF322F40, ["gem", "intermediate"], ["thaumaturge_tinkerer:black_quartz", "thaumaturgetinker:dark_quartz"], "M",
                      {"tip": ["lustrous", "sc:shade"], "setting": ["sc:shade", "lustrous"]}),
    # ---- boss and mob drops from mods we already support (0.37)
    "void_worm_beak": ("Void Worm Beak", 0xFF1F1D3A, ["organic", "endgame"], ["alexsmobs:void_worm_beak"], "X",
                       {"tip": ["sc:void_ripper", "sc:void_edge", "sharp"]}),
    "guster_eye": ("Guster Eye", 0xFFE88E4D, ["organic", "intermediate"], ["alexsmobs:guster_eye"], "M",
                   {"setting": ["sc:farsight", "lucky"]}),
    "shed_snake_skin": ("Shed Snake Skin", 0xFFC8D2DC, ["organic", "basic"], ["alexsmobs:shed_snake_skin"], "E",
                        {"grip": ["flexible", "light"], "binding": ["flexible", "light"], "lining": ["flexible"]}),
    "dragonskin": ("Dragonskin", 0xFF18151A, ["organic", "endgame"], ["irons_spellbooks:dragonskin"], "X",
                   {"grip": ["sc:dragons_vigor", "flexible"], "lining": ["sc:dragonhide", "sc:chant_ward"], "coating": ["sc:dragonhide", "sc:chant_ward", "bastion"]}),
    "divine_pearl": ("Divine Pearl", 0xFFB38B83, ["gem", "intermediate"], ["irons_spellbooks:divine_pearl"], "M",
                     {"setting": ["holy", "lucky"]}),
    "minotaur_horn": ("Minotaur Horn", 0xFF8F6B4A, ["organic", "advanced"], ["thaumictwilight:minotaur_horn"], "L",
                      {"tip": ["crushing", "sc:heavy_blow"]}),
    "gelum_gem": ("Gelum Gem", 0xFF4EC7D8, ["gem", "endgame"], ["thaumictwilight:aurora_crystal"], "X",
                  {"setting": ["chilled", "sc:starlit"]}),
    "ignis_gem": ("Ignis Gem", 0xFFD84E4E, ["gem", "endgame"], ["thaumictwilight:fury_crystal"], "X",
                  {"setting": ["fiery", "mighty"]}),
    "frost_pearl": ("Frost Pearl", 0xFF6B88AF, ["gem", "advanced"], ["thaumictwilight:frost_pearl"], "L",
                    {"setting": ["chilled", "sc:ward_shell"]}),
    "furious_pearl": ("Furious Pearl", 0xFF963F2C, ["gem", "advanced"], ["thaumictwilight:furious_pearl"], "L",
                      {"setting": ["fiery", "mighty"]}),
    "plague_pearl": ("Plague Pearl", 0xFF608A3B, ["gem", "advanced"], ["thaumictwilight:plague_pearl"], "L",
                     {"setting": ["venom", "sc:ward_shell"]}),
    "wraith_heart": ("Wraith Heart", 0xFF7C8493, ["organic", "advanced"], ["eidolon_repraised:wraith_heart"], "M",
                     {"setting": ["sc:shade", "chilled"]}),
    "withered_heart": ("Withered Heart", 0xFF402732, ["organic", "advanced"], ["eidolon_repraised:withered_heart"], "M",
                       {"setting": ["cursed", "sc:wicked"]}),
    "zombie_heart": ("Zombie Heart", 0xFF9A5238, ["organic", "intermediate"], ["eidolon_repraised:zombie_heart"], "E",
                     {"setting": ["renew", "cursed"]}),
    "imbued_bones": ("Imbued Bones", 0xFF6B5F4B, ["organic", "advanced"], ["eidolon_repraised:imbued_bones"], "L",
                     {"rod": ["sc:soul_reaping", "sturdy"]}),
    "chitin_spike": ("Chitin Spike", 0xFF706452, ["organic", "intermediate"], ["antarchy:chitin_spike"], "M",
                     {"tip": ["sharp", "jagged"]}),
    "nyxite_spike": ("Nyxite Spike", 0xFF383354, ["gem", "advanced"], ["antarchy:nyxite_spike"], "L",
                     {"tip": ["sharp", "sc:shade"]}),
    "brutalfly_wing": ("Brutalfly Wing", 0xFF97353B, ["organic", "advanced"], ["antarchy:brutalfly_wing"], "L",
                       {"fletching": []}),
    "eye_of_the_storm": ("Eye of the Storm", 0xFF67A07B, ["gem", "endgame"], ["antarchy:eye_of_the_storm"], "L",
                         {"setting": ["sc:static_charge", "mighty"]}),
    "lucid_eye": ("Lucid Eye", 0xFFB86C63, ["organic", "advanced"], ["antarchy:lucid_eye"], "L",
                  {"setting": ["sc:lucid", "sc:farsight"]}),
    "large_nautilus_shell": ("Comically Large Nautilus Shell", 0xFFA07C68, ["organic", "advanced"],
                             ["hybrid_aquatic:comically_large_nautilus_shell"], "L",
                             {"coating": ["sc:shell_up", "sc:tidal", "bastion"]}),
    "elder_eye": ("Elder Eye", 0xFFB39B8F, ["organic", "advanced"], ["upgrade_aquatic:elder_eye"], "L",
                  {"setting": ["sc:farsight", "swift_swim"]}),
    "utheric_shard": ("Utheric Shard", 0xFF834C3D, ["gem", "intermediate"], ["undergarden:utheric_shard"], "M",
                      {"tip": ["sc:utheric", "sharp"]}),
    # ---- feathers
    "raven_feather": ("Raven Feather", 0xFF353D48, ["organic", "intermediate"],
                      ["twilightforest:raven_feather", "eidolon_repraised:raven_feather"], "M", {"fletching": []}),
    "resplendent_feather": ("Resplendent Feather", 0xFFB3575E, ["organic", "advanced"], ["pastel:resplendent_feather"], "L",
                            {"fletching": []}),
    # ---- Antarchy 2.6: brood fossils, a cleared Brood Womb's reward (or brushed from crystallized amber)
    "brood_claw_fossil": ("Brood Claw Fossil", 0xFF898C56, ["organic", "advanced"], ["antarchy:claw_fossil"], "L",
                          {"tip": ["jagged", "sc:heavy_blow"]}),
    "brood_scale_fossil": ("Brood Scale Fossil", 0xFF848852, ["organic", "advanced"], ["antarchy:scale_fossil"], "L",
                           {"coating": ["sc:scaled", "sc:ward_shell"]}),
    # ---- Antarchy 2.6: Antzilla, the boss summoned in Cavaryn
    "antzilla_scale": ("Antzilla Scale", 0xFF4F7A3A, ["organic", "endgame"], ["antarchy:antzilla_scale"], "X",
                       {"coating": ["sc:radiation_shield", "sc:scaled", "bastion"]}),
    "antzilla_pincer": ("Antzilla Pincer", 0xFF5E6B3C, ["organic", "endgame"], ["antarchy:antzilla_pincer"], "X",
                        {"tip": ["crushing", "jagged", "sc:heavy_blow"]}),
    "fission_heart": ("Fission Heart", 0xFF9BE34A, ["organic", "endgame"], ["antarchy:fission_heart"], "X",
                      {"setting": ["mighty", "sc:ward_shell"], "coating": ["sc:radiation_shield", "mighty", "renew"]}),
    "creaking_heart": ("Creaking Heart", 0xFF6B4A3A, ["organic", "advanced"], ["minecraft:creaking_heart"], "M",
                       {"setting": ["sc:heartwood", "bastion"], "tip": ["sc:heartwood", "sturdy"]}),
}

# items that join materials added before (Aquaculture's own fish bones and fishing line)
EXTRA_ITEMS = {"fishing_line": ["aquaculture:fishing_line"],
               "hogskin": ["mynethersdelight:hoglin_hide"],  # My Nether's Delight: the same hide, cut from hoglins
               "fish_bone": ["aquaculture:fish_bones", "starcatcher:fish_bones"]}

# main materials added in group5.py, and their traits
MAIN_SETS = [
    ("dark_metal", {"main": ["hard", "sturdy", "sc:weakening", "jagged"]}),
    ("neptunium", {"main": ["aquatic", "swift_swim", "sc:tidal", "lustrous"]}),
    ("belzium", {"main": ["hard", "sturdy", "sc:dragonhide", "fireproof"]}),
    ("sapphire", {"main": ["lustrous", "chilled", "hard"]}),
    ("crimson_gem", {"main": ["cursed", "sc:soul_leech", "lustrous"]}),
]

# Silent Gear gear shown upright on Supplementaries pedestals and statues, the Silent Gear arrow in its quiver,
# and the mattock's 3x3 crop harvest from Quark's hoe harvesting
TAGS = {
    "data/supplementaries/tags/item/pedestal_upright.json": [
        "silentgear:sword", "silentgear:katana", "silentgear:machete", "silentgear:dagger", "silentgear:knife",
        "silentgear:spear", "silentgear:trident"],
    "data/supplementaries/tags/item/statue_swords.json": [
        "silentgear:sword", "silentgear:katana", "silentgear:machete", "silentgear:dagger", "silentgear:knife"],
    "data/supplementaries/tags/item/statue_tools.json": [
        "silentgear:pickaxe", "silentgear:axe", "silentgear:shovel", "silentgear:hoe", "silentgear:paxel",
        "silentgear:mattock", "silentgear:hammer", "silentgear:excavator", "silentgear:saw", "silentgear:sickle",
        "silentgear:prospector_hammer", "silentgear:mace"],
    "data/supplementaries/tags/item/quiver_whitelist.json": ["silentgear:arrow"],
    "data/quark/tags/item/big_harvesting_hoes.json": ["silentgear:mattock"],
}
