"""Silent Crossroads' own metals: Silent Gear materials, molten fluids and Foundry data.

Run: python3 tools/add_metals.py
Writes:
  - data/silentcrossroads/silentgear_materials/<id>.json   (materials authored here, not ported)
  - data/c/tags/...                                         (common tags for mods that lack them)
  - data/silentcrossroads/recipe/melting|casting/...        (Productive Metalworks recipes)
  - data/c/tags/fluid/molten_<id>.json, Foundry unit map, language entries
  - src/main/java/.../MoltenMetalsData.java                 (the fluid list the mod registers)

Stats are balanced against Silent Gear 1.21's own metals:
  iron 250 dur / 2 atk / 6 speed / 15 armor, diamond 1561 / 3 / 8 / 20+8,
  crimson steel 2400 / 6 / 15 / 22+10, tyrian steel 3652 / 8 / 18 / 25+12 (Silent Gear's best).
"""
import json
import math
import os
import foundry_all  # noqa: E402  (shared Foundry amounts and ore forms)

HERE = os.path.dirname(__file__)
ROOT = os.path.join(HERE, "..", "src/main/resources")
JAVA = os.path.join(HERE, "..", "src/main/java/io/github/rickygamer28/silentcrossroads/compat/metalworks/MoltenMetalsData.java")
NS = "silentcrossroads"
PMW = "productivemetalworks"
GEM_FLUIDS = {"fluix", "fluxite", "certus_quartz", "zanite"}   # gems whose ingredient tag isn't c:gems/
INGOT, NUGGET, BLOCK = 90, 10, 810

TIERS = {
    "stone": ("stone", "1", "minecraft:incorrect_for_stone_tool"),
    "iron": ("iron", "2", "minecraft:incorrect_for_iron_tool"),
    "diamond": ("diamond", "3", "minecraft:incorrect_for_diamond_tool"),
    "netherite": ("netherite", "4", "minecraft:incorrect_for_netherite_tool"),
    # Allthemodium's own mining tiers (its block tags)
    "allthemodium": ("allthemodium", "5", "c:incorrect_for_allthemodium_tool"),
    "vibranium": ("vibranium", "6", "c:incorrect_for_vibranium_tool"),
    "unobtainium": ("unobtainium", "7", "c:incorrect_for_unobtainium_tool"),
    "allthemodium_alloy": ("allthemodium_alloy", "8", "c:incorrect_for_allthemodiumalloy_tool"),
    # Gobber's own ladder (gobber ore needs netherite, nether gobber needs gobber, end needs nether),
    # but still below Allthemodium: our tags add Allthemodium's and Draconic Evolution's blocks.
    "gobber": ("gobber", "4", "silentcrossroads:incorrect_for_gobber_tools"),
    "gobber_nether": ("gobber_nether", "4", "silentcrossroads:incorrect_for_nether_gobber_tools"),
    "gobber_end": ("gobber_end", "4", "silentcrossroads:incorrect_for_end_gobber_tools"),
}

# Silent Gear ranks tiers by how few blocks their "incorrect" tag holds, so these list the
# higher tiers' blocks instead of copying Gobber's tags (which would let gobber mine ATM ores).
HIGHER_THAN_GOBBER = [
    "#c:needs_allthemodium_tool", "#c:needs_vibranium_tool", "#c:needs_unobtainium_tool",
    "#c:needs_allthemodiumalloy_tool", "#draconicevolution:needs_wyvern_tool",
    "#draconicevolution:needs_awakened_tool", "#draconicevolution:needs_chaotic_tool",
]
TIER_TAGS = {
    "incorrect_for_gobber_tools": ["#c:incorrect_for_overworld_gobber_tool"] + HIGHER_THAN_GOBBER,
    "incorrect_for_nether_gobber_tools": ["#c:incorrect_for_nether_gobber_tool"] + HIGHER_THAN_GOBBER,
    "incorrect_for_end_gobber_tools": ["#c:incorrect_for_end_gobber_tool"] + HIGHER_THAN_GOBBER,
}


def m(name, mod, color, tier, dur, atk, speed, armor, tough, ench, rarity, traits,
      magic=None, magic_armor=None, cats=("metal",), tip=None, rod=None, casting=True, ingredient=None):
    """A material. armor is the full-set total; it is split over the pieces like Silent Gear does."""
    return dict(name=name, mod=mod, color=color, tier=tier, dur=dur, atk=atk, speed=speed, armor=armor,
                tough=tough, ench=ench, rarity=rarity, traits=traits, magic=magic, magic_armor=magic_armor,
                cats=list(cats), tip=tip, rod=rod, casting=casting, ingredient=ingredient)


ARMOR_ONLY = [{"type": "silentgear:gear_type", "gear_type": "silentgear:armor"}]

# ---------------------------------------------------------------- materials authored here
# id: material spec. Ingredient is always #c:ingots/<ingot_tag or id>.
MATERIALS = {
    # Group 2: Productive Metalworks already melts these; only the Silent Gear material was missing
    "constantan": m("Constantan", "immersiveengineering", 0xFFE0A070, "iron", 420, 2.5, 6.5, 16, 0.0, 12, 25,
                    [("silentgear:malleable", 2), ("silentgear:soft", 1)]),
    "iridium": m("Iridium", "alltheores", 0xFFD5DCE6, "diamond", 1300, 3.0, 9.0, 18, 4.0, 18, 55,
                 [("silentgear:hard", 2), ("silentgear:lustrous", 1)]),
    "allthemodium": m("Allthemodium", "allthemodium", 0xFFFFEF0E, "allthemodium", 4200, 9.0, 16.0, 26, 13.0, 25, 90,
                      [("silentgear:malleable", 4), ("silentgear:crushing", 3), ("silentgear:brilliant", 1, ARMOR_ONLY),
                       ("silentgear:swift_swim", 2, ARMOR_ONLY)], cats=("metal", "endgame")),
    "vibranium": m("Vibranium", "allthemodium", 0xFF2FB9B4, "vibranium", 5200, 10.0, 18.0, 28, 14.0, 28, 95,
                   [("silentgear:malleable", 5), ("silentgear:crushing", 4), ("silentgear:flame_ward", 1),
                    ("silentgear:cure_wither", 1)], cats=("metal", "endgame")),
    "unobtainium": m("Unobtainium", "allthemodium", 0xFFC55BD9, "unobtainium", 6500, 12.0, 22.0, 30, 16.0, 32, 100,
                     [("silentgear:malleable", 5), ("silentgear:crushing", 5), ("silentgear:flame_ward", 1),
                      ("silentgear:cure_wither", 1), ("silentgear:void_ward", 1)], cats=("metal", "endgame")),

    # Group 3: new molten metals
    "dragonsteel_fire": m("Fire Dragonsteel", "iceandfire", 0xFFD9542B, "netherite", 3400, 9.0, 13.0, 26, 11.0, 20, 95,
                          [("silentgear:fiery", 2), ("silentgear:flame_ward", 1), ("silentgear:malleable", 3)],
                          cats=("metal", "endgame")),
    "dragonsteel_ice": m("Ice Dragonsteel", "iceandfire", 0xFF8ED6F0, "netherite", 3400, 9.0, 13.0, 26, 11.0, 20, 95,
                         [("silentgear:chilled", 3), ("silentgear:snow_walker", 1), ("silentgear:malleable", 3)],
                         cats=("metal", "endgame")),
    "dragonsteel_lightning": m("Lightning Dragonsteel", "iceandfire", 0xFF9C6BE0, "netherite", 3400, 9.0, 13.0, 26, 11.0,
                               20, 95, [("silentgear:accelerate", 2), ("silentgear:light", 2), ("silentgear:malleable", 3)],
                               cats=("metal", "endgame")),
    "soul_stained_steel": m("Soul Stained Steel", "malum", 0xFF7B4FA8, "diamond", 1000, 4.0, 7.5, 20, 3.0, 16, 60,
                            [("silentcrossroads:weakening", 1), ("silentgear:cursed", 1)], magic=5.0, magic_armor=10.0),
    "hallowed_gold": m("Hallowed Gold", "malum", 0xFFF2D17A, "iron", 320, 2.0, 12.0, 12, 0.0, 26, 60,
                       [("silentgear:holy", 2), ("silentgear:brilliant", 1)], magic=4.0, magic_armor=12.0),
    "deorum": m("Deorum", "forbidden_arcanus", 0xFFF5B84A, "iron", 600, 3.0, 10.0, 16, 1.0, 22, 65,
                [("silentgear:holy", 1), ("silentgear:lucky", 2)], magic=3.0),
    "draconium": m("Draconium", "draconicevolution", 0xFF7A3FB2, "netherite", 2600, 7.0, 14.0, 22, 7.0, 18, 85,
                   [("silentgear:magnetic", 2), ("silentgear:hard", 2)], cats=("metal", "endgame")),
    "awakened_draconium": m("Awakened Draconium", "draconicevolution", 0xFFF07A1E, "allthemodium", 4800, 11.0, 20.0, 28,
                            14.0, 24, 100, [("silentgear:magnetic", 3), ("silentgear:renew", 2), ("silentgear:flame_ward", 1)],
                            cats=("metal", "endgame")),
    "gobber": m("Gobber", "gobber2", 0xFF4D9CE0, "gobber", 1800, 4.0, 9.0, 19, 2.0, 15, 50,
                [("silentgear:lucky", 1), ("silentgear:flexible", 2)]),
    "gobber_nether": m("Nether Gobber", "gobber2", 0xFFC2362D, "gobber_nether", 2600, 6.0, 12.0, 22, 5.0, 17, 65,
                       [("silentgear:flame_ward", 1), ("silentgear:flexible", 3)]),
    "gobber_end": m("End Gobber", "gobber2", 0xFF33C8A8, "gobber_end", 3500, 8.0, 15.0, 24, 7.0, 20, 80,
                    [("silentgear:void_ward", 1), ("silentgear:renew", 2)], cats=("metal", "endgame")),
    "ferricore": m("Ferricore", "justdirethings", 0xFF8FA0A8, "iron", 650, 2.5, 7.0, 16, 1.0, 12, 30,
                   [("silentgear:magnetic", 1), ("silentgear:malleable", 2)]),
    "blazegold": m("Blazegold", "justdirethings", 0xFFFF9E2C, "iron", 450, 3.0, 11.0, 13, 0.0, 22, 45,
                   [("silentgear:fiery", 1), ("silentgear:flame_ward", 1)]),
    "energized_steel": m("Energized Steel", "powah", 0xFFE6C36B, "iron", 750, 3.0, 9.0, 17, 1.0, 14, 40,
                         [("silentgear:accelerate", 1), ("silentgear:sturdy", 1)]),

    # Ender IO alloys (redstone alloy already is a Silent Gear material)
    "conductive_alloy": m("Conductive Alloy", "enderio", 0xFFE8A783, "stone", 220, 1.5, 6.0, 11, 0.0, 14, 20,
                          [("silentgear:soft", 1), ("silentgear:malleable", 1)]),
    "energetic_alloy": m("Energetic Alloy", "enderio", 0xFFF0A23C, "iron", 600, 3.0, 10.0, 16, 2.0, 20, 45,
                         [("silentgear:accelerate", 1), ("silentgear:lustrous", 1)]),
    "vibrant_alloy": m("Vibrant Alloy", "enderio", 0xFFA6E05A, "diamond", 1400, 5.0, 13.0, 19, 4.0, 22, 65,
                       [("silentgear:accelerate", 2), ("silentgear:light", 1)]),
    "pulsating_alloy": m("Pulsating Alloy", "enderio", 0xFF6FD9A6, "iron", 500, 2.5, 8.0, 15, 1.0, 18, 40,
                         [("silentgear:void_ward", 1), ("silentgear:flexible", 1)]),
    "dark_steel": m("Dark Steel", "enderio", 0xFF4F4F55, "diamond", 1500, 4.0, 8.0, 21, 4.0, 12, 55,
                    [("silentgear:sturdy", 2), ("silentgear:hard", 2)]),
    "end_steel": m("End Steel", "enderio", 0xFFE6E3B5, "netherite", 3200, 7.0, 13.0, 24, 8.0, 16, 85,
                   [("silentgear:sturdy", 3), ("silentgear:void_ward", 1)], cats=("metal", "endgame")),
    "soularium": m("Soularium", "enderio", 0xFF6B4E35, "iron", 700, 3.0, 7.0, 15, 2.0, 14, 45,
                   [("silentcrossroads:withering", 1), ("silentgear:ancient", 1)]),

    # ---- Missed metals found in the pack audit (Group 4)
    "eclipse_alloy": m("Eclipse Alloy", "justdirethings", 0xFF4B3A78, "netherite", 3000, 8.0, 15.0, 24, 7.0, 20, 85,
                       [("silentgear:renew", 2), ("silentgear:accelerate", 2), ("silentgear:void_ward", 1)],
                       cats=("metal", "endgame"), ingredient="c:ingots/eclipsealloy"),
    "malignant_pewter": m("Malignant Pewter", "malum", 0xFF8C9590, "diamond", 1600, 5.0, 9.0, 21, 4.0, 18, 70,
                          [("silentcrossroads:weakening", 2), ("silentgear:sturdy", 1)], magic=7.0, magic_armor=14.0),
    "obsidiansteel": m("Obsidiansteel", "forbidden_arcanus", 0xFF4A3F5C, "diamond", 1700, 4.5, 8.0, 21, 4.0, 14, 60,
                       [("silentgear:sturdy", 2), ("silentgear:flame_ward", 1)]),
    "ghost_ingot": m("Ghost Ingot", "iceandfire", 0xFFB8F0E0, "diamond", 1100, 4.0, 10.0, 18, 2.0, 22, 70,
                     [("silentgear:light", 2), ("silentgear:void_ward", 1)], ingredient="c:ingots/ghost"),
    "ancient_metal": m("Ancient Metal", "cataclysm", 0xFFC9A66B, "diamond", 1400, 5.0, 9.0, 20, 3.0, 16, 65,
                       [("silentgear:ancient", 2), ("silentgear:hard", 1)]),
    "black_steel": m("Black Steel", "cataclysm", 0xFF34343C, "diamond", 1300, 4.5, 8.0, 20, 3.0, 12, 55,
                     [("silentgear:heavy", 1), ("silentgear:sturdy", 2)]),
    "cursium": m("Cursium", "cataclysm", 0xFF4FC9B8, "netherite", 3000, 8.0, 13.0, 25, 9.0, 22, 90,
                 [("silentcrossroads:withering", 1), ("silentgear:cursed", 1), ("silentgear:renew", 1)],
                 cats=("metal", "endgame")),
    "enderite": m("Enderite", "cataclysm", 0xFF5B3C8C, "netherite", 3200, 8.0, 15.0, 25, 9.0, 20, 90,
                  [("silentgear:void_ward", 1), ("silentgear:accelerate", 2)], cats=("metal", "endgame")),
    # Allthemodium's alloys: the top of the ladder, mine everything
    "vibranium_allthemodium_alloy": m("Vibranium-Allthemodium Alloy", "allthemodium", 0xFF7BD38E, "allthemodium_alloy",
                                      6000, 11.0, 20.0, 29, 15.0, 30, 100,
                                      [("silentgear:malleable", 5), ("silentgear:crushing", 4), ("silentgear:flame_ward", 1),
                                       ("silentgear:swift_swim", 2, ARMOR_ONLY)], cats=("metal", "endgame")),
    "unobtainium_allthemodium_alloy": m("Unobtainium-Allthemodium Alloy", "allthemodium", 0xFFE08BB0,
                                        "allthemodium_alloy", 7000, 12.5, 22.0, 30, 16.0, 32, 100,
                                        [("silentgear:malleable", 5), ("silentgear:crushing", 5), ("silentgear:void_ward", 1),
                                         ("silentgear:brilliant", 1, ARMOR_ONLY)], cats=("metal", "endgame")),
    "unobtainium_vibranium_alloy": m("Unobtainium-Vibranium Alloy", "allthemodium", 0xFF8C7BE0, "allthemodium_alloy",
                                     8000, 13.0, 24.0, 31, 17.0, 34, 100,
                                     [("silentgear:malleable", 5), ("silentgear:crushing", 5), ("silentgear:void_ward", 1),
                                      ("silentgear:cure_wither", 1), ("silentgear:flame_ward", 1)], cats=("metal", "endgame")),

    # ---- Gems and crystals: crafting table, like Silent Gear's own gems
    "celestigem": m("Celestigem", "justdirethings", 0xFF8FE6F2, "diamond", 1700, 4.5, 12.0, 19, 3.0, 24, 75,
                    [("silentgear:lustrous", 2), ("silentgear:light", 1)], cats=("gem",), casting=False,
                    ingredient="c:gems/celestigem"),
    "time_crystal": m("Time Crystal", "justdirethings", 0xFF60E040, "iron", 700, 2.5, 14.0, 14, 1.0, 26, 70,
                      [("silentgear:accelerate", 3)], cats=("gem",), casting=False, ingredient="c:gems/time_crystal"),
    "arcane_crystal": m("Arcane Crystal", "forbidden_arcanus", 0xFFD8B3F5, "iron", 750, 3.0, 9.0, 15, 1.0, 26, 60,
                        [("silentgear:brilliant", 1), ("silentgear:lustrous", 1)], magic=6.0, magic_armor=12.0,
                        cats=("gem",), casting=False, ingredient="c:gems/arcane_crystal"),
    "blazing_crystal": m("Blazing Crystal", "powah", 0xFFFFA43A, "iron", 500, 3.0, 9.0, 14, 0.0, 16, 35,
                         [("silentgear:fiery", 1), ("silentgear:flame_ward", 1)], cats=("gem",), casting=False,
                         ingredient="c:gems/blazing_crystal"),
    "niotic_crystal": m("Niotic Crystal", "powah", 0xFF7FB8F0, "diamond", 1200, 3.5, 10.0, 17, 2.0, 18, 50,
                        [("silentgear:accelerate", 1), ("silentgear:lustrous", 1)], cats=("gem",), casting=False,
                        ingredient="c:gems/niotic_crystal"),
    "spirited_crystal": m("Spirited Crystal", "powah", 0xFF8BEA6B, "diamond", 1800, 4.5, 12.0, 20, 4.0, 20, 65,
                          [("silentgear:accelerate", 2), ("silentgear:light", 1)], cats=("gem",), casting=False,
                          ingredient="c:gems/spirited_crystal"),
    "nitro_crystal": m("Nitro Crystal", "powah", 0xFFE85050, "netherite", 2600, 7.0, 16.0, 23, 6.0, 22, 85,
                       [("silentgear:accelerate", 3), ("silentgear:magnetic", 1)], cats=("gem", "endgame"), casting=False,
                       ingredient="c:gems/nitro_crystal"),

    # ---- 0.11 pack rescan: metals no material used yet (bedrockium got a molten form in 0.13)
    "bedrockium": m("Bedrockium", "excessive_utilities", 0xFF4A4A4A, "netherite", 3600, 8.5, 9.0, 25, 12.0, 8, 85,
                    [("silentgear:heavy", 1), ("silentgear:adamant", 2)], cats=("metal", "endgame")),
    "unstable_ingot": m("Unstable Ingot", "excessive_utilities", 0xFFE8E8F0, "diamond", 1000, 4.5, 13.0, 18, 3.0, 20,
                        70, [("silentgear:jagged", 2), ("silentgear:brittle", 1)], casting=False),
    "buddysteel": m("Buddysteel", "buddycards", 0xFF8AB0D8, "iron", 400, 2.5, 7.0, 15, 0.5, 22, 40,
                    [("silentgear:lucky", 1), ("silentgear:malleable", 1)], casting=False),
    # ---- 0.14: Aether, Undergarden, Botania, Embers, Iron's Spells, Oritech, Industrial Foregoing
    # early (iron tier)
    "zanite": m("Zanite", "aether", 0xFF8A5AD8, "iron", 500, 2.5, 8.0, 15, 0.5, 14, 35,
                [("silentgear:lustrous", 1)], cats=("gem",), casting=False, ingredient="c:gems/zanite"),
    "cloggrum": m("Cloggrum", "undergarden", 0xFF8A7A6A, "iron", 380, 2.5, 6.0, 16, 0.5, 10, 25,
                  [("silentgear:sturdy", 1)], casting=False, ingredient="c:ingots/cloggrum"),
    "froststeel": m("Froststeel", "undergarden", 0xFF9AD0E8, "iron", 520, 3.0, 6.5, 17, 1.0, 12, 40,
                    [("silentgear:chilled", 1)], casting=False, ingredient="c:ingots/froststeel"),
    "regalium": m("Regalium", "undergarden", 0xFFE8C85A, "iron", 450, 2.0, 10.0, 14, 0.0, 25, 55,
                  [("silentgear:brilliant", 1)], cats=("gem",), casting=False, ingredient="c:gems/regalium"),
    "manasteel": m("Manasteel", "botania", 0xFF4A8AE8, "iron", 600, 3.0, 7.5, 17, 1.0, 18, 45,
                   [("silentgear:malleable", 1)], casting=False, ingredient="c:ingots/manasteel"),
    # mid (diamond tier)
    "gravitite": m("Gravitite", "aether", 0xFFD05AC8, "diamond", 1500, 4.0, 9.5, 20, 3.0, 16, 60,
                   [("silentgear:light", 2)], casting=False, ingredient="c:ingots/gravitite"),
    "utherium": m("Utherium", "undergarden", 0xFFD84A5A, "diamond", 1300, 4.0, 9.0, 19, 2.0, 18, 60,
                  [("silentgear:sharp", 2)], cats=("gem",), casting=False, ingredient="c:gems/utherium"),
    "elementium": m("Elementium", "botania", 0xFFE87AC8, "diamond", 1100, 3.5, 9.0, 19, 2.0, 20, 60,
                    [("silentgear:light", 1)], casting=False, ingredient="c:ingots/elementium"),
    "mana_diamond": m("Mana Diamond", "botania", 0xFF5AD8E8, "diamond", 1700, 3.5, 9.0, 20, 3.0, 24, 65,
                      [("silentgear:lustrous", 2)], cats=("gem",), casting=False, ingredient="c:gems/mana_diamond"),
    "dawnstone": m("Dawnstone", "embers", 0xFFE8A04A, "diamond", 1000, 3.5, 9.0, 18, 2.0, 16, 55,
                   [("silentgear:heat_resistant", 2)], casting=False, ingredient="c:ingots/dawnstone"),
    "dwarven_mithril": m("Dwarven Mithril", "embers", 0xFFC4D6B1, "diamond", 1600, 4.0, 10.0, 20, 4.0, 18, 65,
                         [("silentgear:hard", 2)], casting=False, ingredient="c:ingots/dwarven_mithril"),
    "arcane_ingot": m("Arcane Ingot", "irons_spellbooks", 0xFF5A8AD8, "diamond", 1000, 3.5, 9.0, 18, 2.0, 22, 55,
                      [("silentgear:lustrous", 2)], magic=5.0, magic_armor=12.0, casting=False,
                      ingredient="silentcrossroads:materials/arcane_ingot"),
    "mithril": m("Mithril", "irons_spellbooks", 0xFFB8D8E8, "diamond", 1800, 4.5, 11.0, 21, 5.0, 22, 70,
                 [("silentgear:light", 2)], magic=6.0, magic_armor=14.0, casting=False, ingredient="silentcrossroads:materials/mithril"),
    "energite": m("Energite", "oritech", 0xFFE070F0, "diamond", 1200, 4.0, 11.0, 19, 3.0, 16, 60,
                  [("silentgear:accelerate", 2)], casting=False, ingredient="c:ingots/energite"),
    "fluxite": m("Fluxite", "oritech", 0xFF8A50C8, "diamond", 900, 3.5, 12.0, 17, 1.0, 22, 55,
                 [("silentgear:accelerate", 2)], cats=("gem",), casting=False, ingredient="c:gems/fluxite"),
    "pink_slime": m("Pink Slime", "industrialforegoing", 0xFFF08AC8, "diamond", 1200, 4.0, 10.0, 19, 3.0, 18, 60,
                    [("silentgear:flexible", 2)], casting=False, ingredient="c:ingots/pink_slime"),
    # late (netherite tier)
    "forgotten_metal": m("Forgotten Metal", "undergarden", 0xFF6AB8A0, "netherite", 2400, 7.0, 12.0, 22, 8.0, 18, 80,
                         [("silentgear:hard", 3)], cats=("metal", "endgame"), casting=False,
                         ingredient="c:ingots/forgotten_metal"),
    "terrasteel": m("Terrasteel", "botania", 0xFF5AD85A, "netherite", 2600, 7.5, 14.0, 23, 9.0, 22, 85,
                    [("silentgear:renew", 2)], cats=("metal", "endgame"), casting=False, ingredient="c:ingots/terrasteel"),
    "gaia": m("Gaia Spirit Ingot", "botania", 0xFFE8E8F0, "netherite", 3600, 8.5, 17.0, 25, 12.0, 25, 95,
              [("silentgear:mighty", 3)], cats=("metal", "endgame"), casting=False, ingredient="c:ingots/gaia"),
    "dragonstone": m("Dragonstone", "botania", 0xFFE85AA0, "netherite", 2200, 6.5, 13.0, 22, 7.0, 26, 85,
                     [("silentgear:lustrous", 3)], cats=("gem", "endgame"), casting=False,
                     ingredient="c:gems/dragonstone"),
    "pyrium": m("Pyrium", "irons_spellbooks", 0xFFE86A2A, "netherite", 2300, 7.0, 13.0, 22, 8.0, 20, 80,
                [("silentgear:fiery", 1)], magic=7.0, cats=("metal", "endgame"), casting=False,
                ingredient="silentcrossroads:materials/pyrium"),
    "adamant": m("Adamant", "oritech", 0xFF5A6A8A, "netherite", 2800, 7.5, 14.0, 23, 9.0, 18, 80,
                 [("silentgear:hard", 3)], cats=("metal", "endgame"), casting=False, ingredient="c:ingots/adamant"),
    "duratium": m("Duratium", "oritech", 0xFF8A8AA0, "netherite", 3500, 7.0, 12.0, 24, 11.0, 14, 85,
                  [("silentgear:sturdy", 3)], cats=("metal", "endgame"), casting=False, ingredient="c:ingots/duratium"),
    "prometheum": m("Prometheum", "oritech", 0xFF8AC8E8, "netherite", 3300, 8.5, 16.0, 24, 11.0, 20, 90,
                    [("silentgear:accelerate", 3)], cats=("metal", "endgame"), casting=False,
                    ingredient="c:ingots/prometheum"),

    # ---- 0.17: Avaritia (Re:Avaritia). Crystal Matrix tops the netherite band, Neutronium sits between Awakened
    # Draconium and Vibranium, and Infinity is the strongest material in the mod, above the Allthemodium alloys.
    "crystal_matrix": m("Crystal Matrix", "avaritia", 0xFF6FE0E8, "netherite", 3500, 8.0, 17.0, 25, 11.5, 24, 90,
                        [("silentgear:lustrous", 3), ("silentgear:refractive", 1)], cats=("metal", "endgame"),
                        casting=False, ingredient="silentcrossroads:materials/crystal_matrix"),
    "neutronium": m("Neutronium", "avaritia", 0xFF5A5A5E, "allthemodium", 4900, 10.5, 19.5, 28, 14.5, 22, 95,
                    [("silentgear:heavy", 2), ("silentgear:crushing", 3)], cats=("metal", "endgame"), casting=False,
                    ingredient="c:ingots/neutronium"),
    "infinity": m("Infinity", "avaritia", 0xFFE8E8F0, "allthemodium_alloy", 9000, 14.0, 26.0, 32, 18.0, 36, 100,
                  [("silentgear:mighty", 3), ("silentgear:renew", 2)], cats=("metal", "endgame"), casting=False,
                  ingredient="silentcrossroads:materials/infinity"),

    # ---- 0.17: Book of Dragons (was Dragons of Berk), Randomium
    "gronckle_iron": m("Gronckle Iron", "bookofdragons", 0xFF9DAAB2, "diamond", 1450, 3.5, 9.5, 19, 3.0, 14, 60,
                       [("silentgear:light", 1), ("silentgear:sturdy", 2)], casting=False,
                       ingredient="silentcrossroads:materials/gronckle_iron"),
    "randomium": m("Randomium", "randomium", 0xFFB966C1, "diamond", 1100, 3.5, 10.0, 18, 2.0, 24, 70,
                   [("silentgear:lucky", 2)], cats=("gem",), casting=False, ingredient="silentcrossroads:materials/randomium"),

    "perfect_buddysteel": m("Perfect Buddysteel", "buddycards", 0xFFE8C860, "diamond", 1300, 3.5, 10.0, 19, 3.0, 26,
                            70, [("silentgear:lucky", 2), ("silentgear:fortunate", 1)], casting=False),
}

# Tags we add for items whose mod doesn't tag them (all optional)
GEM_TAGS = {
    "gems/celestigem": ["justdirethings:celestigem"],
    "gems/time_crystal": ["justdirethings:time_crystal"],
    "gems/blazing_crystal": ["powah:crystal_blazing"],
    "gems/niotic_crystal": ["powah:crystal_niotic"],
    "gems/spirited_crystal": ["powah:crystal_spirited"],
    "gems/nitro_crystal": ["powah:crystal_nitro"],
    "ingots/bedrockium": ["excessive_utilities:bedrockium_ingot"],
    "gems/zanite": ["aether:zanite_gemstone"],
    "ingots/gravitite": ["aether:enchanted_gravitite"],
    "ingots/manasteel": ["botania:manasteel_ingot"],
    "ingots/elementium": ["botania:elementium_ingot"],
    "ingots/terrasteel": ["botania:terrasteel_ingot"],
    "ingots/gaia": ["botania:gaia_ingot"],
    "gems/mana_diamond": ["botania:mana_diamond"],
    "gems/dragonstone": ["botania:dragonstone"],
    "silentcrossroads:materials/arcane_ingot": ["irons_spellbooks:arcane_ingot"],
    # Iron's Spells' own metals only, since their traits come from Iron's Spells
    "silentcrossroads:materials/mithril": ["irons_spellbooks:mithril_ingot"],
    "silentcrossroads:materials/gronckle_iron": ["bookofdragons:gronckle_iron", "dragonsofberk:gronckle_iron"],
    "silentcrossroads:materials/crystal_matrix": ["avaritia:crystal_matrix_ingot"],
    "silentcrossroads:materials/infinity": ["avaritia:infinity_ingot"],
    "silentcrossroads:materials/randomium": ["randomium:randomium"],
    "silentcrossroads:materials/pyrium": ["irons_spellbooks:pyrium_ingot"],
    "ingots/unstable_ingot": ["excessive_utilities:unstable_ingot"],
    "ingots/buddysteel": ["buddycards:buddysteel_ingot"],
    "ingots/perfect_buddysteel": ["buddycards:perfect_buddysteel_ingot"],
    # Ichorium: Thaumaturge Tinkerer's (which tags its ingot and nugget) and Thaumaturgic Tinkerer's (no tags)
    "ingots/ichorium": ["thaumaturge_tinkerer:ichor_ingot", "thaumaturgictinkerer:ichorium_ingot", "thaumaturgetinker:ichorium"],
    "nuggets/ichorium": ["thaumaturge_tinkerer:ichor_nugget", "thaumaturgictinkerer:ichorium_nugget", "thaumaturgetinker:ichor_nugget"],
    "storage_blocks/ichorium": ["thaumaturge_tinkerer:ichor_block", "thaumaturgictinkerer:ichorium_block"],
}

# ---------------------------------------------------------------- molten metals
# id: (mod, english fluid name, colour, light, melt temperature,
#      {form: item id or #tag}, common tags to add {tag: item})
# forms: ingot, nugget, block, raw. Items without a common tag get one added.
FLUIDS = {
    # Twilight Forest / Cataclysm (materials ported in tools/port_materials.py)
    "fiery": ("twilightforest", "Molten Fiery Metal", 0xFFF08A1C, 15, 1300,
              {"ingot": "#c:ingots/fiery", "block": "#c:storage_blocks/fiery"},
              {"ingots/fiery": "twilightforest:fiery_ingot", "storage_blocks/fiery": "twilightforest:fiery_block"}),
    "ironwood": ("twilightforest", "Molten Ironwood", 0xFF8C7A55, 6, 900,
                 {"ingot": "#c:ingots/ironwood", "block": "#c:storage_blocks/ironwood", "raw": ("#c:raw_materials/ironwood", 180)},
                 {"ingots/ironwood": "twilightforest:ironwood_ingot", "storage_blocks/ironwood": "twilightforest:ironwood_block"}),
    "knightmetal": ("twilightforest", "Molten Knightmetal", 0xFFC9D6A3, 8, 1100,
                    {"ingot": "#c:ingots/knightmetal", "block": "#c:storage_blocks/knightmetal",
                     "raw": ("#c:raw_materials/knightmetal", 90)},
                    {"ingots/knightmetal": "twilightforest:knightmetal_ingot",
                     "storage_blocks/knightmetal": "twilightforest:knightmetal_block"}),
    "steeleaf": ("twilightforest", "Molten Steeleaf", 0xFF5FA33A, 6, 700,
                 {"ingot": "#c:ingots/steeleaf", "block": "#c:storage_blocks/steeleaf"},
                 {"ingots/steeleaf": "twilightforest:steeleaf_ingot", "storage_blocks/steeleaf": "twilightforest:steeleaf_block"}),
    "ignitium": ("cataclysm", "Molten Ignitium", 0xFFFFB52E, 15, 1500,
                 {"ingot": "#c:ingots/ignitium", "block": "#c:storage_blocks/ignitium"},
                 {"ingots/ignitium": "cataclysm:ignitium_ingot", "storage_blocks/ignitium": "cataclysm:ignitium_block"}),
    "witherite": ("cataclysm", "Molten Witherite", 0xFF4A3A5C, 8, 1400,
                  {"ingot": "#c:ingots/witherite", "block": "#c:storage_blocks/witherite"},
                  {"ingots/witherite": "cataclysm:witherite_ingot", "storage_blocks/witherite": "cataclysm:witherite_block"}),

    # Ice and Fire: the hottest metal there is, needs soul lava or high-powered heating coils
    "dragonsteel_fire": ("iceandfire", "Molten Fire Dragonsteel", 0xFFD9542B, 15, 2000,
                         {"ingot": "#c:ingots/dragonsteel_fire", "block": "#c:storage_blocks/dragonsteel_fire"},
                         {"ingots/dragonsteel_fire": "iceandfire:dragonsteel_fire_ingot",
                          "storage_blocks/dragonsteel_fire": "iceandfire:dragonsteel_fire_block"}),
    "dragonsteel_ice": ("iceandfire", "Molten Ice Dragonsteel", 0xFF8ED6F0, 10, 2000,
                        {"ingot": "#c:ingots/dragonsteel_ice", "block": "#c:storage_blocks/dragonsteel_ice"},
                        {"ingots/dragonsteel_ice": "iceandfire:dragonsteel_ice_ingot",
                         "storage_blocks/dragonsteel_ice": "iceandfire:dragonsteel_ice_block"}),
    "dragonsteel_lightning": ("iceandfire", "Molten Lightning Dragonsteel", 0xFF9C6BE0, 12, 2000,
                              {"ingot": "#c:ingots/dragonsteel_lightning", "block": "#c:storage_blocks/dragonsteel_lightning"},
                              {"ingots/dragonsteel_lightning": "iceandfire:dragonsteel_lightning_ingot",
                               "storage_blocks/dragonsteel_lightning": "iceandfire:dragonsteel_lightning_block"}),
    # Malum
    "soul_stained_steel": ("malum", "Molten Soul Stained Steel", 0xFF7B4FA8, 8, 1200,
                           {"ingot": "#c:ingots/soul_stained_steel", "nugget": "#c:nuggets/soul_stained_steel",
                            "block": "#c:storage_blocks/soul_stained_steel"},
                           {"ingots/soul_stained_steel": "malum:soul_stained_steel_ingot",
                            "nuggets/soul_stained_steel": "malum:soul_stained_steel_nugget",
                            "storage_blocks/soul_stained_steel": "malum:block_of_soul_stained_steel"}),
    "hallowed_gold": ("malum", "Molten Hallowed Gold", 0xFFF2D17A, 10, 1000,
                      {"ingot": "#c:ingots/hallowed_gold", "nugget": "#c:nuggets/hallowed_gold",
                       "block": "#c:storage_blocks/hallowed_gold"},
                      {"ingots/hallowed_gold": "malum:hallowed_gold_ingot", "nuggets/hallowed_gold": "malum:hallowed_gold_nugget",
                       "storage_blocks/hallowed_gold": "malum:block_of_hallowed_gold"}),
    # Forbidden Arcanus (already tagged)
    "deorum": ("forbidden_arcanus", "Molten Deorum", 0xFFF5B84A, 10, 1100,
               {"ingot": "#c:ingots/deorum", "nugget": "#c:nuggets/deorum", "block": "#c:storage_blocks/deorum"}, {}),
    # Draconic Evolution (already tagged)
    "draconium": ("draconicevolution", "Molten Draconium", 0xFF7A3FB2, 12, 1500,
                  {"ingot": "#c:ingots/draconium", "nugget": "#c:nuggets/draconium", "block": "#c:storage_blocks/draconium"}, {}),
    "awakened_draconium": ("draconicevolution", "Molten Awakened Draconium", 0xFFF07A1E, 15, 2500,
                           {"ingot": "#c:ingots/draconium_awakened", "nugget": "#c:nuggets/draconium_awakened",
                            "block": "#c:storage_blocks/draconium_awakened"}, {}),
    # Gobber
    "gobber": ("gobber2", "Molten Gobber", 0xFF4D9CE0, 8, 1000,
               {"ingot": "#c:ingots/gobber", "block": "#c:storage_blocks/gobber"},
               {"storage_blocks/gobber": "gobber2:gobber2_block"}),
    "gobber_nether": ("gobber2", "Molten Nether Gobber", 0xFFC2362D, 10, 1300,
                      {"ingot": "#c:ingots/gobber_nether", "block": "#c:storage_blocks/gobber_nether"},
                      {"storage_blocks/gobber_nether": "gobber2:gobber2_block_nether"}),
    "gobber_end": ("gobber2", "Molten End Gobber", 0xFF33C8A8, 12, 1500,
                   {"ingot": "#c:ingots/gobber_end", "block": "#c:storage_blocks/gobber_end"},
                   {"storage_blocks/gobber_end": "gobber2:gobber2_block_end"}),
    # Just Dire Things
    "ferricore": ("justdirethings", "Molten Ferricore", 0xFF8FA0A8, 6, 1000,
                  {"ingot": "#c:ingots/ferricore", "block": "#c:storage_blocks/ferricore",
                   "raw": ("#c:raw_materials/ferricore", 180)},
                  {"storage_blocks/ferricore": "justdirethings:ferricore_block"}),
    "blazegold": ("justdirethings", "Molten Blazegold", 0xFFFF9E2C, 12, 1200,
                  {"ingot": "#c:ingots/blazegold", "block": "#c:storage_blocks/blazegold",
                   "raw": ("#c:raw_materials/blazegold", 180)},
                  {"storage_blocks/blazegold": "justdirethings:blazegold_block"}),
    # Powah
    "energized_steel": ("powah", "Molten Energized Steel", 0xFFE6C36B, 8, 1100,
                        {"ingot": "#c:ingots/energized_steel", "block": "#c:storage_blocks/energized_steel"},
                        {"ingots/energized_steel": "powah:steel_energized",
                         "storage_blocks/energized_steel": "powah:energized_steel_block"}),
    # Ender IO (already tagged)
    **{name: ("enderio", english, color, light, temp,
              {"ingot": f"#c:ingots/{name}", "nugget": f"#c:nuggets/{name}", "block": f"#c:storage_blocks/{name}"}, {})
       for name, english, color, light, temp in [
           ("conductive_alloy", "Molten Conductive Alloy", 0xFFE8A783, 6, 900),
           ("redstone_alloy", "Molten Redstone Alloy", 0xFFC23B33, 7, 900),
           ("energetic_alloy", "Molten Energetic Alloy", 0xFFF0A23C, 10, 1100),
           ("vibrant_alloy", "Molten Vibrant Alloy", 0xFFA6E05A, 12, 1300),
           ("pulsating_alloy", "Molten Pulsating Alloy", 0xFF6FD9A6, 10, 1100),
           ("dark_steel", "Molten Dark Steel", 0xFF4F4F55, 6, 1300),
           ("end_steel", "Molten End Steel", 0xFFE6E3B5, 10, 1500),
           ("soularium", "Molten Soularium", 0xFF6B4E35, 6, 1000),
       ]},
    # ---- Group 4: metals found in the pack audit
    "eclipse_alloy": ("justdirethings", "Molten Eclipse Alloy", 0xFF4B3A78, 10, 1500,
                      {"ingot": "#c:ingots/eclipsealloy", "block": "#c:storage_blocks/eclipsealloy",
                       "raw": ("#c:raw_materials/eclipsealloy", 180)},
                      {"storage_blocks/eclipsealloy": "justdirethings:eclipsealloy_block"}),
    "malignant_pewter": ("malum", "Molten Malignant Pewter", 0xFF8C9590, 6, 1300,
                         {"ingot": "#c:ingots/malignant_pewter", "nugget": "#c:nuggets/malignant_pewter",
                          "block": "#c:storage_blocks/malignant_pewter"},
                         {"ingots/malignant_pewter": "malum:malignant_pewter_ingot",
                          "nuggets/malignant_pewter": "malum:malignant_pewter_nugget",
                          "storage_blocks/malignant_pewter": "malum:block_of_malignant_pewter"}),
    "obsidiansteel": ("forbidden_arcanus", "Molten Obsidiansteel", 0xFF4A3F5C, 8, 1500,
                      {"ingot": "#c:ingots/obsidiansteel", "block": "#c:storage_blocks/obsidiansteel"}, {}),
    "ghost": ("iceandfire", "Molten Ghost Metal", 0xFFB8F0E0, 8, 1200,
              {"ingot": "#c:ingots/ghost"}, {"ingots/ghost": "iceandfire:ghost_ingot"}),
    "ancient_metal": ("cataclysm", "Molten Ancient Metal", 0xFFC9A66B, 8, 1300,
                      {"ingot": "#c:ingots/ancient_metal", "nugget": "#c:nuggets/ancient_metal",
                       "block": "#c:storage_blocks/ancient_metal"},
                      {"ingots/ancient_metal": "cataclysm:ancient_metal_ingot",
                       "nuggets/ancient_metal": "cataclysm:ancient_metal_nugget",
                       "storage_blocks/ancient_metal": "cataclysm:ancient_metal_block"}),
    "black_steel": ("cataclysm", "Molten Black Steel", 0xFF34343C, 4, 1300,
                    {"ingot": "#c:ingots/black_steel", "nugget": "#c:nuggets/black_steel",
                     "block": "#c:storage_blocks/black_steel"},
                    {"ingots/black_steel": "cataclysm:black_steel_ingot",
                     "nuggets/black_steel": "cataclysm:black_steel_nugget",
                     "storage_blocks/black_steel": "cataclysm:black_steel_block"}),
    "cursium": ("cataclysm", "Molten Cursium", 0xFF4FC9B8, 12, 1800,
                {"ingot": "#c:ingots/cursium", "block": "#c:storage_blocks/cursium"},
                {"ingots/cursium": "cataclysm:cursium_ingot", "storage_blocks/cursium": "cataclysm:cursium_block"}),
    "enderite": ("cataclysm", "Molten Enderite", 0xFF5B3C8C, 12, 1800,
                 {"ingot": "#c:ingots/enderite", "block": "#c:storage_blocks/enderite"},
                 {"ingots/enderite": "cataclysm:enderite_ingot", "storage_blocks/enderite": "cataclysm:enderite_block"}),
    # Allthemodium's alloys melt only with soul lava or high-powered heating coils
    **{name: ("allthemodium", english, color, 15, 3000,
              {"ingot": f"#c:ingots/{name}", "block": f"#c:storage_blocks/{name}"}, {})
       for name, english, color in [
           ("vibranium_allthemodium_alloy", "Molten Vibranium-Allthemodium Alloy", 0xFF7BD38E),
           ("unobtainium_allthemodium_alloy", "Molten Unobtainium-Allthemodium Alloy", 0xFFE08BB0),
           ("unobtainium_vibranium_alloy", "Molten Unobtainium-Vibranium Alloy", 0xFF8C7BE0),
       ]},
}


def write(path, obj):
    path = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def split_armor(total):
    helmet, chest, legs = round(total * 0.18), round(total * 0.36), round(total * 0.28)
    return {"armor/helmet": float(helmet), "armor/chestplate": float(chest),
            "armor/leggings": float(legs), "armor/boots": float(total - helmet - chest - legs)}


def tier_obj(tier):
    name, hint, tag = TIERS[tier]
    return {"incorrect_blocks_for_tool": tag, "level_hint": hint, "name": name}


# Mod-made rods (c:rods/...) that can stand in for a rod part of the same material
ROD_TAGS = {
    "allthemodium": "c:rods/allthemodium", "vibranium": "c:rods/vibranium", "unobtainium": "c:rods/unobtainium",
    "constantan": "c:rods/constantan", "iridium": "c:rods/iridium", "chrome": "c:rods/chrome",
    "nichrome": "c:rods/nichrome", "gobber": "c:rods/gobber_rod", "gobber_nether": "c:rods/gobber_rod_nether",
    "gobber_end": "c:rods/gobber_rod_end",
}


# One stat ladder for every authored material, built around Silent Gear's own metals and gems
# (iron 250 durability, diamond 1561, crimson steel 2400, tyrian steel 3652). Within a band, materials keep
# their order: the strongest of a tier gets the top of the band, the weakest the bottom.
LADDER = {
    #            durability     attack      speed        armor        toughness
    "stone":     ((140, 220),   (1.0, 1.5), (4.0, 6.0),  (9, 12),     (0.0, 0.5)),
    "iron":      ((250, 650),   (2.0, 3.5), (6.0, 12.0), (13, 18),    (0.0, 2.0)),
    "diamond":   ((900, 1800),  (3.0, 4.5), (8.0, 13.0), (18, 22),    (4.0, 8.0)),
    "netherite": ((2000, 3700), (6.0, 8.5), (13.0, 18.0), (22, 25),   (8.0, 12.0)),
}
BAND_OF_TIER = {"stone": "stone", "iron": "iron", "diamond": "diamond", "gobber": "diamond",
                "netherite": "netherite", "gobber_nether": "netherite", "gobber_end": "netherite"}
# Above netherite each material is set by hand: Allthemodium's ladder, with its alloys on top
TOP = {  # durability, attack, speed, armor, toughness
    "allthemodium": (4200, 9.0, 18.0, 26, 13.0),
    "red_matter": (4400, 9.5, 19.0, 26, 13.0),
    "awakened_draconium": (4600, 10.0, 19.0, 27, 14.0),
    "neutronium": (4900, 10.5, 19.5, 28, 14.5),
    "vibranium": (5200, 10.5, 20.0, 28, 14.0),
    "chaos_heart": (5800, 11.5, 21.0, 28, 15.0),
    "unobtainium": (6500, 12.0, 22.0, 29, 16.0),
    "vibranium_allthemodium_alloy": (7000, 12.5, 23.0, 30, 16.0),
    "unobtainium_allthemodium_alloy": (7500, 13.0, 24.0, 30, 17.0),
    "unobtainium_vibranium_alloy": (8000, 13.5, 25.0, 31, 17.0),
    "infinity": (9000, 14.0, 26.0, 32, 18.0),
}
STATS = ("dur", "atk", "speed", "armor", "tough")
ORIGINAL_BANDS = {}  # harvest tiers whose band the balance review moved, with the band they are ranked in
# Set by their own gear alone since 0.20, so they take no place in their tier's ranking (Mystical Agriculture's
# essence metals: native_gear.NATIVE)
RANKED_APART = {"inferium", "prudentium", "tertium", "imperium"}


def rebalance(materials):
    """Puts every authored material on LADDER (or TOP). Changes the specs in place."""
    # each material keeps its place among the tier it was ranked in before the balance review's tier moves, so a
    # move changes only the material that moved
    import native_gear
    rank_bands = {**BAND_OF_TIER, **{t: b for t, b in ORIGINAL_BANDS.items()}}
    bands = {}
    for mid, s in materials.items():
        band = rank_bands.get(s.get("rank_tier", s["tier"]))
        if band and mid not in TOP and mid not in RANKED_APART:
            bands.setdefault(band, []).append(mid)
    # Ranks are counted among the balance population only (0.37's materials, balance.py's balance_population.json):
    # a material added later takes the place its stat would have among them, without moving anyone else's
    import balance
    for band, mids in bands.items():
        ranges = LADDER[band]
        for i, stat in enumerate(STATS):
            lo, hi = ranges[i]
            original = {m: materials[m][stat] for m in mids}
            ordered = sorted((m for m in mids if balance.in_population(m)), key=lambda m: (original[m], m))
            n = len(ordered)
            for mid in mids:
                # ties share a value: use the rank of the first material with that value (read from the values
                # before this pass, so a material already moved doesn't break the tie); a newcomer counts the
                # population's materials below its value
                first = sum(1 for m in ordered if original[m] < original[mid])
                frac = min(1.0, first / (n - 1)) if n > 1 else 0.5
                value = lo + (hi - lo) * frac
                materials[mid][stat] = round(value) if stat in ("dur", "armor") else round(value * 2) / 2
    # materials with gear of their own in their mod: that gear on Silent Gear's scale (native_gear.py), with armor
    # following their place in the tier like their tools
    for mid, s in materials.items():
        if mid not in native_gear.NATIVE or mid in native_gear.KEEP or mid in TOP:
            continue
        conv = native_gear.to_silent_gear(mid, s["tier"], BAND_OF_TIER, LADDER)
        if not conv:
            continue
        _raw, lim, band = conv
        for k, v in lim.items():
            s[k] = round(v) if k == "dur" else round(v * 2) / 2
        (d_lo, d_hi), _a, _sp, (a_lo, a_hi), (t_lo, t_hi) = LADDER[band]
        f = min(1.0, max(0.0, (s["dur"] - d_lo) / (d_hi - d_lo)))
        s["armor"] = round(a_lo + (a_hi - a_lo) * f)
        s["tough"] = round((t_lo + (t_hi - t_lo) * f) * 2) / 2
    for mid, parent in native_gear.RECIPE_FLOORS.items():
        if mid in materials and parent in materials:
            for stat in STATS:
                materials[mid][stat] = max(materials[mid][stat], materials[parent][stat])
    for mid, values in TOP.items():
        if mid in materials:
            for stat, value in zip(STATS, values):
                materials[mid][stat] = value


def material_json(mid, s, ingredient_tag):
    tier_rank = int(TIERS[s["tier"]][1])
    cats = list(s["cats"])
    if not any(c in cats for c in ("basic", "intermediate", "advanced", "endgame")):
        cats.append(["basic", "basic", "intermediate", "advanced", "endgame"][min(tier_rank, 4)])
    if s["casting"]:
        cats.append("casting")  # cast-only with Silent Gear Metalworks; ignored without it

    main = {
        "durability": float(s["dur"]),
        "armor_durability": float(round(s["dur"] / 60 + 10)),
        "enchantment_value": float(s["ench"]),
        "rarity": float(s["rarity"]),
        "charging_value": 0.8,
        "harvest_tier": tier_obj(s["tier"]),
        "harvest_speed": float(s["speed"]),
        "attack_damage": float(s["atk"]),
        "magic_damage": float(s["magic"] if s["magic"] is not None else round(s["atk"] * 0.6, 1)),
        "attack_speed": 0.0,
        "ranged_damage": float(round(1.5 + s["atk"] * 0.3, 1)),
        "draw_speed": 0.0,
        "projectile_speed": 1.0,
        "projectile_accuracy": 1.0,
        "armor": float(s["armor"]),
        **split_armor(s["armor"]),
        "armor_toughness": float(s["tough"]),
        "magic_armor": float(s["magic_armor"] if s["magic_armor"] is not None else round(s["armor"] * 0.4)),
        "traits": [{"conditions": t[2] if len(t) > 2 else [], "level": t[1], "trait": t[0]} for t in s["traits"]],
    }
    tip = s["tip"] or {
        "durability": {"operation": "ADD", "value": float(round(s["dur"] * 0.15))},
        "harvest_speed": {"operation": "ADD", "value": float(round(s["speed"] * 0.15, 1))},
        "attack_damage": {"operation": "ADD", "value": float(round(s["atk"] * 0.25, 1))},
        "rarity": {"operation": "ADD", "value": float(round(s["rarity"] * 0.25))},
        "harvest_tier": tier_obj(s["tier"]),
    }
    rod = s["rod"] or {"durability": {"operation": "MULTIPLY_TOTAL", "value": 0.2}}
    props = {"silentgear:main": main, "silentgear:rod": rod, "silentgear:tip": tip}
    first_trait = [{"conditions": [], "level": 1, "trait": s["traits"][0][0]}] if s["traits"] else []
    if tier_rank >= 4:
        # High tiers also coat other gear, like netherite: a share of their strength plus their tier
        k = round(0.3 + 0.1 * (tier_rank - 4), 2)
        props["silentgear:coating"] = {
            "durability": {"operation": "MULTIPLY_TOTAL", "value": k},
            "armor_durability": {"operation": "MULTIPLY_TOTAL", "value": k},
            "attack_damage": {"operation": "MULTIPLY_TOTAL", "value": round(k * 0.8, 2)},
            "harvest_speed": {"operation": "MULTIPLY_TOTAL", "value": round(k * 0.4, 2)},
            "armor_toughness": {"operation": "ADD", "value": float(round(s["tough"] * 0.5, 1))},
            "enchantment_value": {"operation": "ADD", "value": 5.0},
            "harvest_tier": tier_obj(s["tier"]),
            "traits": first_trait,
        }
    if "gem" in s["cats"]:
        props["silentgear:setting"] = {"traits": first_trait}  # jewelry
    return {
        "type": "silentgear:simple",
        "parent": "silentgear:empty",
        "crafting": {"can_salvage": True, "categories": cats, "gear_type_blacklist": [],
                     "ingredient": {"tag": ingredient_tag},
                     "part_substitutes": {"silentgear:rod": {"tag": ROD_TAGS[mid]}} if mid in ROD_TAGS else {}},
        "display": {"color": "#%08X" % s["color"], "main_texture_type": "HIGH_CONTRAST",
                    "name": {"translate": f"material.{NS}.{mid}"}, "name_prefix": ""},
        "properties": props,
    }


def loaded(*mods):
    return [{"type": "neoforge:mod_loaded", "modid": m} for m in mods if m]


def not_empty(tag):
    return {"type": "neoforge:not", "value": {"type": "neoforge:tag_empty", "tag": tag}}


def main():
    for name, values in TIER_TAGS.items():
        write(f"data/{NS}/tags/block/{name}.json",
              {"replace": False, "values": [{"id": v, "required": False} for v in values]})
    for tag, items in GEM_TAGS.items():
        ns, path = tag.split(":", 1) if ":" in tag else ("c", tag)
        write(f"data/{ns}/tags/item/{path}.json",
              {"replace": False, "values": [{"id": i, "required": False} for i in items]})
    lang = {}

    # Materials
    for mid, s in MATERIALS.items():
        ingot_tag = s["ingredient"] or (FLUIDS[mid][5]["ingot"][1:] if mid in FLUIDS else f"c:ingots/{mid}")
        write(f"data/{NS}/silentgear_materials/{mid}.json", material_json(mid, s, ingot_tag))
        lang[f"material.{NS}.{mid}"] = s["name"]

    # Fluids and Foundry data
    units = {}
    java_rows = []
    for fid, (mod, english, color, light, temp, forms, ctags) in FLUIDS.items():
        fluid = f"{NS}:molten_{fid}"
        fluid_tag = f"c:molten_{fid}"
        write(f"data/c/tags/fluid/molten_{fid}.json", {"replace": False, "values": [{"id": fluid, "required": False}]})
        for tag, item in ctags.items():
            # keep any other mod's items joined to the same tag (GEM_TAGS, written above)
            items = [item] + [i for i in GEM_TAGS.get(f"c:{tag}", []) if i != item]
            write(f"data/c/tags/item/{tag}.json", {"replace": False, "values": [{"id": i, "required": False} for i in items]})

        # gems (Fluix, Certus Quartz...) melt 100 mB a gem and cast in the gem cast, like Productive Metalworks' diamond
        main_tag = forms["ingot"][1:] if "ingot" in forms else None
        is_gem = bool(main_tag) and (main_tag.startswith("c:gems/") or fid in GEM_FLUIDS)
        one = foundry_all.GEM if is_gem else INGOT
        block = foundry_all.GEM_BLOCK if is_gem else BLOCK
        for form, source in forms.items():
            amount = {"ingot": one, "nugget": NUGGET, "block": block}.get(form)
            if form == "raw":
                source, amount = source
            tag = source[1:]
            name = "gem" if form == "ingot" and is_gem else form
            stale = os.path.join(ROOT, f"data/{NS}/recipe/melting/{fid}_ingot.json")
            if name == "gem" and os.path.exists(stale):
                os.remove(stale)
            write(f"data/{NS}/recipe/melting/{fid}_{name}.json", {
                "neoforge:conditions": loaded(PMW, mod) + [not_empty(tag)],
                "type": f"{PMW}:item_melting",
                "ingredient": {"tag": tag},
                "maximum_temperature": 0,
                "minimum_temperature": temp,
                "result": [{"amount": amount, "id": fluid}],
            })
        # ores, raw ores and blocks melt straight into the metal, with Productive Metalworks' iron multipliers
        if main_tag:
            have = set(forms) | ({"raw"} if "raw" in forms else set())
            for form, recipe in foundry_all.ore_forms(fluid, mod, temp, main_tag.rsplit("/", 1)[-1],
                                                      "gem" if is_gem else "metal", have):
                write(f"data/{NS}/recipe/melting/{fid}_{form}.json", recipe)

        # Casting back. Result items come from the tag the recipe melts, resolved at load time is not
        # possible, so cast into the mod's own item.
        def first_item(form):
            tag = forms[form][1:]
            short = tag.split(":", 1)[1]
            return ctags.get(short) or CAST_RESULTS.get((fid, form))

        for form, cast, kind, amount in (("ingot", f"{PMW}:{'gem' if is_gem else 'ingot'}_cast", "item_casting", one),
                                          ("nugget", f"{PMW}:nugget_cast", "item_casting", NUGGET),
                                          ("block", None, "block_casting", block)):
            if form not in forms:
                continue
            item = first_item(form)
            if not item:
                raise SystemExit(f"no cast result for {fid} {form}")
            # the result is one mod's item: that mod has to be there too, not just someone's tag
            item_mod = item.split(":")[0]
            item_mod = None if item_mod in ("minecraft", NS, "silentgear", mod) else item_mod
            recipe = {"neoforge:conditions": loaded(PMW, mod, item_mod) + [not_empty(forms[form][1:])],
                      "type": f"{PMW}:{kind}",
                      "cast": {"item": cast} if cast else [], "consume_cast": False,
                      "fluid": {"amount": amount, "tag": fluid_tag}, "result": {"count": 1, "id": item}}
            name = "gem" if form == "ingot" and is_gem else form
            stale = os.path.join(ROOT, f"data/{NS}/recipe/casting/{fid}_ingot.json")
            if name == "gem" and os.path.exists(stale):
                os.remove(stale)
            write(f"data/{NS}/recipe/casting/{fid}_{name}.json", recipe)

        units[fluid] = {"neoforge:conditions": loaded(PMW),
                        "units": [{"amount": one, "unit": "gem"}, {"amount": block, "unit": "block"}] if is_gem else
                                 [{"amount": NUGGET, "unit": "nugget"}, {"amount": INGOT, "unit": "ingot"},
                                  {"amount": BLOCK, "unit": "block"}]}
        lang[f"fluid_type.{NS}.molten_{fid}"] = english
        java_rows.append(f'            new Spec("{fid}", 0x{color:08X}, {light}, {temp})')

    # Crossroads alloys: with Productive Metalworks they are mixed in the Gear Forge (GearForgeBlockEntity) into
    # their own molten metal, which casts into the alloy ingot and melts back
    import sys
    sys.path.insert(0, HERE)
    from alloy_defs import ALLOYS
    from alloy_defs import EXTERNAL_MOLTEN
    tag_temp = {forms["ingot"][1:]: spec[4] for spec in FLUIDS.values() for forms in [spec[5]] if "ingot" in forms}
    for tag, (mod, fluid, temp) in EXTERNAL_MOLTEN.items():
        tag_temp[tag] = temp
        write(f"data/c/tags/fluid/molten_{tag.split('/')[-1]}.json",
              {"replace": False, "values": [{"id": fluid, "required": False}]})
    mats = os.path.join(ROOT, f"data/{NS}/silentgear_materials")
    # metals and gems that got their molten form from tools/foundry_all.py melt at their stage's temperature
    for _mid, _r in json.load(open(os.path.join(HERE, "foundry_items.json"))).items():
        _path = os.path.join(mats, f"{_mid}.json")
        if _r["tag"] not in tag_temp and os.path.exists(_path):
            _cats = json.load(open(_path))["crafting"]["categories"]
            tag_temp[_r["tag"]] = foundry_all.TEMP[next((c for c in _cats if c in foundry_all.TEMP), "intermediate")]
    for a in ALLOYS:
        temps = []
        for parent in a.parents:
            from alloy_defs import material_file
            tag = json.load(open(material_file(parent, ROOT)))["crafting"]["ingredient"].get("tag")
            if tag not in tag_temp:
                raise SystemExit(f"alloy {a.id}: parent {parent} ({tag}) has no molten metal")
            temps.append(tag_temp[tag])
        fid, temp = a.id, max(temps)
        fluid = f"{NS}:molten_{fid}"
        cond = loaded(PMW, *a.mods)
        write(f"data/c/tags/fluid/molten_{fid}.json", {"replace": False, "values": [{"id": fluid, "required": False}]})
        write(f"data/{NS}/recipe/melting/{fid}_ingot.json", {
            "neoforge:conditions": cond, "type": f"{PMW}:item_melting", "ingredient": {"tag": f"c:ingots/{fid}"},
            "maximum_temperature": 0, "minimum_temperature": temp, "result": [{"amount": INGOT, "id": fluid}]})
        write(f"data/{NS}/recipe/casting/{fid}_ingot.json", {
            "neoforge:conditions": cond, "type": f"{PMW}:item_casting", "cast": {"item": f"{PMW}:ingot_cast"},
            "consume_cast": False, "fluid": {"amount": INGOT, "tag": f"c:molten_{fid}"},
            "result": {"count": 1, "id": f"{NS}:{fid}_ingot"}})
        units[fluid] = {"neoforge:conditions": loaded(PMW),
                        "units": [{"amount": NUGGET, "unit": "nugget"}, {"amount": INGOT, "unit": "ingot"},
                                  {"amount": BLOCK, "unit": "block"}]}
        lang[f"fluid_type.{NS}.molten_{fid}"] = f"Molten {a.name}"
        java_rows.append(f'            new Spec("{fid}", 0xFF{a.colors[0].upper()}, 10, {temp})')

    # Only added when Productive Metalworks is installed (CompatPacks.java), so the data map type exists
    path = f"compat/{PMW}/data/{PMW}/data_maps/fluid/unit_map.json"
    existing = json.load(open(os.path.join(ROOT, path)))
    existing["values"].update(units)
    write(path, existing)

    lang_path = f"assets/{NS}/lang/en_us.json"
    d = json.load(open(os.path.join(ROOT, lang_path)))
    d.update(lang)
    write(lang_path, d)

    with open(JAVA, "w") as f:
        f.write("package io.github.rickygamer28.silentcrossroads.compat.metalworks;\n\n"
                "import java.util.List;\n\n"
                "/** Generated by tools/add_metals.py - edit the script, not this file. */\n"
                "final class MoltenMetalsData {\n"
                "    record Spec(String name, int color, int light, int temperature) {}\n\n"
                "    static final List<Spec> ALL = List.of(\n" + ",\n".join(java_rows) + "\n    );\n\n"
                "    private MoltenMetalsData() {}\n}\n")
    print(f"{len(MATERIALS)} materials, {len(FLUIDS)} molten metals")


# Cast results for forms whose items are already tagged by their own mod
CAST_RESULTS = {
    ("deorum", "ingot"): "forbidden_arcanus:deorum_ingot",
    ("deorum", "nugget"): "forbidden_arcanus:deorum_nugget",
    ("deorum", "block"): "forbidden_arcanus:deorum_block",
    ("draconium", "ingot"): "draconicevolution:draconium_ingot",
    ("draconium", "nugget"): "draconicevolution:draconium_nugget",
    ("draconium", "block"): "draconicevolution:draconium_block",
    ("eclipse_alloy", "ingot"): "justdirethings:eclipsealloy_ingot",
    ("obsidiansteel", "ingot"): "forbidden_arcanus:obsidiansteel_ingot",
    ("obsidiansteel", "block"): "forbidden_arcanus:obsidiansteel_block",
    **{(n, form): f"allthemodium:{n}_{'ingot' if form == 'ingot' else 'block'}"
       for n in ("vibranium_allthemodium_alloy", "unobtainium_allthemodium_alloy", "unobtainium_vibranium_alloy")
       for form in ("ingot", "block")},
    ("awakened_draconium", "ingot"): "draconicevolution:awakened_draconium_ingot",
    ("awakened_draconium", "nugget"): "draconicevolution:awakened_draconium_nugget",
    ("awakened_draconium", "block"): "draconicevolution:awakened_draconium_block",
    ("gobber", "ingot"): "gobber2:gobber2_ingot",
    ("gobber_nether", "ingot"): "gobber2:gobber2_ingot_nether",
    ("gobber_end", "ingot"): "gobber2:gobber2_ingot_end",
    ("ferricore", "ingot"): "justdirethings:ferricore_ingot",
    ("blazegold", "ingot"): "justdirethings:blazegold_ingot",
    **{(n, "ingot"): f"enderio:{n}_ingot" for n in ("conductive_alloy", "redstone_alloy", "energetic_alloy", "vibrant_alloy",
                                                   "pulsating_alloy", "dark_steel", "end_steel", "soularium")},
    **{(n, "nugget"): f"enderio:{n}_nugget" for n in ("conductive_alloy", "redstone_alloy", "energetic_alloy", "vibrant_alloy",
                                                     "pulsating_alloy", "dark_steel", "end_steel", "soularium")},
    **{(n, "block"): f"enderio:{n}_block" for n in ("conductive_alloy", "redstone_alloy", "energetic_alloy", "vibrant_alloy",
                                                   "pulsating_alloy", "dark_steel", "end_steel", "soularium")},
}

import group5  # noqa: E402

group5.add(MATERIALS, FLUIDS, GEM_TAGS, CAST_RESULTS, m)

import compat_018  # noqa: E402

_mats, _tags, _top = compat_018.metals(m)
assert not set(_mats) & set(MATERIALS), set(_mats) & set(MATERIALS)
MATERIALS.update(_mats)
GEM_TAGS.update(_tags)
TOP.update(_top)

# ----------------------------------------------------------------------------------------------- endgame
# Endgame materials take the numbers of their own mod's gear, read from each mod's tool tier (uses / attack bonus /
# mining speed), so a Silent Gear tool of Infinity hits like Avaritia's Infinity sword. Mining speed never drops
# below the top of the netherite band (Silent Gear's own Tyrian Steel mines at 18), since Silent Gear's netherite
# tier already sits above vanilla's. Gear that never breaks in its own mod (ProjectE, Mystical Agriculture,
# Draconic Evolution's energy tools) gets 9001, Allthemodium's number.
ENDGAME = {  # durability, attack, speed          source mod's own tier
    "dark_matter": (7500, 9.0, 18.0),             # ProjectE dark matter: unbreakable, sword +9, efficiency 14
    "allthemodium": (9001, 12.0, 18.0),           # Allthemodium: 9001 uses, +12, speed 15
    "red_matter": (9001, 12.0, 19.0),             # ProjectE red matter: unbreakable, sword +12, efficiency 16
    "awakened_draconium": (9001, 16.0, 25.0),     # Draconic Evolution draconic tier: speed 25, 12.25 base + modules
    "supremium": (9001, 20.0, 25.0),              # Mystical Agriculture supremium: unbreakable, +20, speed 25
    "dragonsteel_fire": (8000, 21.0, 18.0),       # Ice and Fire dragonsteel: 8000 uses, 25 damage, speed 10
    "dragonsteel_ice": (8000, 21.0, 18.0),
    "dragonsteel_lightning": (8000, 21.0, 18.0),
    "insanium": (9001, 22.5, 27.5),               # Mystical Agradditions: between supremium and awakened
    "chaos_heart": (9001, 24.0, 50.0),            # Draconic Evolution chaotic tier: speed 50, 17.5 base + modules
    "vibranium": (9001, 25.0, 20.0),              # Allthemodium: 9001, +25, speed 16
    "awakened_supremium": (9001, 25.0, 30.0),     # Mystical Agriculture: unbreakable, +25, speed 30
    "unobtainium": (9001, 35.0, 22.0),            # Allthemodium: 9001, +35, speed 18
    "crystal_matrix": (8888, 50.0, 50.0),         # Avaritia crystal: 8888, +50, speed 50
    "vibranium_allthemodium_alloy": (9001, 55.0, 33.0),    # Allthemodium alloys: 9001, +65, speed 35
    "unobtainium_allthemodium_alloy": (9001, 60.0, 34.0),
    "unobtainium_vibranium_alloy": (9001, 65.0, 35.0),
    "neutronium": (9500, 75.0, 75.0),             # Avaritia: between crystal matrix and infinity
    "infinity": (9999, 100.0, 100.0),             # Avaritia infinity: 9999, +100, speed 100
}
# ProjectExpansion's matters have no tools of their own: they climb from red matter to just under crystal matrix
for _i, _mid in enumerate(row[0] for row in compat_018.MATTERS):
    _f = (_i + 1) / len(compat_018.MATTERS)
    ENDGAME[_mid] = (9001, round(12 * (45 / 12) ** _f * 2) / 2, round(19 * (45 / 19) ** _f * 2) / 2)


def _armor(atk):
    """Armor and toughness grow with attack: 26 / 13 at dark matter up to 55 / 40 at infinity (Avaritia's set)."""
    f = max(0.0, (math.log(atk) - math.log(9)) / (math.log(100) - math.log(9)))
    return round(26 + 29 * f), round((13 + 27 * f) * 2) / 2


for _mid, (_dur, _atk, _speed) in ENDGAME.items():
    TOP[_mid] = (_dur, _atk, _speed, *_armor(_atk))

# Tier moves from the balance review (native_gear.py): these metals' own gear is strong for a higher tier
import native_gear  # noqa: E402
ORIGINAL_BANDS = {t: BAND_OF_TIER[t] for t in native_gear.BAND_MOVES}
for _mid, _tier in native_gear.TIER_MOVES.items():
    MATERIALS[_mid]["rank_tier"] = MATERIALS[_mid]["tier"]
    MATERIALS[_mid]["tier"] = _tier
BAND_OF_TIER.update(native_gear.BAND_MOVES)
MATERIALS["imperium"]["tier"] = "netherite"  # Imperium tools mine what netherite does

# Crossroads alloy parents that had no molten form, so the Gear Forge can mix every alloy
FLUIDS["bedrockium"] = ("excessive_utilities", "Molten Bedrockium", 0xFF4A4A4A, 4, 3000,
                        {"ingot": "#c:ingots/bedrockium"}, {"ingots/bedrockium": "excessive_utilities:bedrockium_ingot"})
FLUIDS["fluix"] = ("ae2", "Molten Fluix", 0xFF8A4FD8, 10, 1200, {"ingot": "#c:gems/fluix"},
                   {"gems/fluix": "ae2:fluix_crystal"})
for _fid, (_mod, _name, _color, _light, _temp, _tag, _item) in {
    "terrasteel": ("botania", "Terrasteel", 0xFF4CB84C, 9, 1300, "c:ingots/terrasteel", "botania:terrasteel_ingot"),
    "manasteel": ("botania", "Manasteel", 0xFF4A8CE0, 8, 900, "c:ingots/manasteel", "botania:manasteel_ingot"),
    "gravitite": ("aether", "Gravitite", 0xFFD05AC8, 9, 1000, "c:ingots/gravitite", "aether:enchanted_gravitite"),
    "mithril": ("irons_spellbooks", "Mithril", 0xFFA9C7E0, 6, 1100, "silentcrossroads:materials/mithril",
                "irons_spellbooks:mithril_ingot"),
    "pyrium": ("irons_spellbooks", "Pyrium", 0xFFD84A1A, 12, 1400, "silentcrossroads:materials/pyrium",
               "irons_spellbooks:pyrium_ingot"),
    "dawnstone": ("embers", "Dawnstone", 0xFFE8B04A, 10, 1000, "c:ingots/dawnstone", "embers:dawnstone_ingot"),
    "fluxite": ("oritech", "Fluxite", 0xFF8A50C8, 11, 1200, "c:gems/fluxite", "oritech:fluxite"),
    "andesite_alloy": ("create", "Andesite Alloy", 0xFFA8A89A, 4, 800, "silentcrossroads:materials/andesite_alloy",
                       "create:andesite_alloy"),
    "certus_quartz": ("ae2", "Certus Quartz", 0xFFB8D8F0, 6, 900, "c:gems/certus_quartz", "ae2:certus_quartz_crystal"),
    "zanite": ("aether", "Zanite", 0xFF8A5AE0, 6, 900, "c:gems/zanite", "aether:zanite_gemstone"),
    "elementium": ("botania", "Elementium", 0xFFF08AC8, 9, 1100, "c:ingots/elementium", "botania:elementium_ingot"),
    "neutronium": ("avaritia", "Neutronium", 0xFF4A4A52, 6, 3000, "c:ingots/neutronium", "avaritia:neutron_ingot"),
    "infinity": ("avaritia", "Infinity", 0xFFF0F0F0, 15, 3000, "silentcrossroads:materials/infinity",
                 "avaritia:infinity_ingot"),
}.items():  # more Crossroads alloy parents (elvenguard steel and the rest)
    FLUIDS[_fid] = (_mod, f"Molten {_name}", _color, _light, _temp, {"ingot": "#" + _tag}, {})
    CAST_RESULTS[(_fid, "ingot")] = _item

if __name__ == "__main__":
    rebalance(MATERIALS)
    main()
