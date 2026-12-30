"""Group 5: ProjectE, Mystical Agriculture (+ Agradditions), Occultism, Applied Energistics 2, Refined Storage,
Eidolon, Ender IO crystals, Malum's cthonic gold, Thaumaturge and its add-ons, plus every other metal or gem the
LOKOpack audit found without a Silent Gear material.

Metals melt and cast in the Foundry; gems stay on the crafting table.
Item ids come from the pack's jars, or from each mod's source for mods not in the pack
(Mystical Agriculture, Agradditions, Occultism, AE2, Eidolon). Every tag entry is optional, so a missing mod
or a renamed item only means the material has nothing to craft it from.
"""


import json
import os

INDEXES = [f"/home/claude/scripts/jarindex{i}.json" for i in (1, 2, 3, 4, 5)]  # built by tools/build_jarindex.py


def pack_tags():
    """c tags read from the pack's jars (a dev-time index; missing files just mean no lookups)."""
    tags = {}
    for path in INDEXES:
        if os.path.exists(path):
            for k, v in json.load(open(path))["tags"].items():
                tags.setdefault(k, []).extend(x for x in v if isinstance(x, str) and not x.startswith("#"))
    return tags


def add(MATERIALS, FLUIDS, GEM_TAGS, CAST_RESULTS, m):
    A = []  # (id, material) in order
    tags = pack_tags()

    def tagged(tag):
        items = tags.get(tag) or GEM_TAGS.get(tag) or []
        return items[0] if items else None

    def metal(mid, name, mod, color, tier, dur, atk, spd, armor, tough, ench, rarity, traits, temp, light=8,
              ingot=None, nugget=None, block=None, raw=None, tag=None, magic=None, cats=("metal",)):
        """tag: the c:ingots/<tag> name (defaults to the id). Items listed are added to the c tags."""
        tag = tag or mid
        A.append((mid, m(name, mod, color, tier, dur, atk, spd, armor, tough, ench, rarity, traits,
                         magic=magic, magic_armor=(magic * 2 if magic else None), cats=cats,
                         ingredient=f"c:ingots/{tag}")))
        forms = {"ingot": f"#c:ingots/{tag}"}
        ctags = {}
        if ingot:
            ctags[f"ingots/{tag}"] = ingot
        if nugget:
            forms["nugget"] = f"#c:nuggets/{tag}"
            ctags[f"nuggets/{tag}"] = nugget
        if block:
            forms["block"] = f"#c:storage_blocks/{tag}"
            ctags[f"storage_blocks/{tag}"] = block
        if raw:
            forms["raw"] = (f"#c:raw_materials/{tag}", 180)
            ctags[f"raw_materials/{tag}"] = raw
        FLUIDS[mid] = (mod, f"Molten {name}", color, light, temp, forms, ctags)
        ingot = ingot or tagged(f"c:ingots/{tag}")
        block = block or (tagged(f"c:storage_blocks/{tag}") if "block" in forms else None)
        for form, item in (("ingot", ingot), ("nugget", nugget), ("block", block)):
            if item:
                CAST_RESULTS[(mid, form)] = item

    def gem(mid, name, mod, color, tier, dur, atk, spd, armor, tough, ench, rarity, traits, items, tag=None,
            magic=None, cats=("gem",)):
        """items: item ids added to the gem tag (c:gems/<tag>, or a full tag id containing ':')."""
        tag = tag or f"c:gems/{mid}"
        A.append((mid, m(name, mod, color, tier, dur, atk, spd, armor, tough, ench, rarity, traits,
                         magic=magic, magic_armor=(magic * 2 if magic else None), cats=cats, casting=False,
                         ingredient=tag)))
        if items:
            GEM_TAGS[tag] = items

    T = lambda *pairs: list(pairs)  # noqa: E731

    # ---------------------------------------------------------------- Thaumaturge and add-ons
    metal("thaumium", "Thaumium", "thaumaturge", 0xFF6B5BA8, "iron", 750, 3.0, 7.5, 17, 1.0, 25, 45,
          T(("silentgear:lustrous", 1), ("silentgear:malleable", 1)), 1100,
          nugget="thaumaturge:nugget_thaumium", magic=4.0)
    metal("void_metal", "Void Metal", "thaumaturge", 0xFF2A1F3D, "diamond", 1400, 5.0, 9.0, 21, 2.5, 20, 70,
          T(("silentgear:renew", 2), ("silentgear:cursed", 1)), 1400, nugget="thaumaturge:nugget_void", magic=6.0)
    metal("mithrillium", "Mithrillium", "thaumadditions", 0xFF7FE6D8, "diamond", 1800, 5.5, 10.0, 21, 3.0, 24, 75,
          T(("silentgear:renew", 2), ("silentgear:light", 1)), 1500,
          nugget="thaumadditions:mithrillium_nugget", block="thaumadditions:mithrillium_block", magic=8.0)
    metal("adaminite", "Adaminite", "thaumadditions", 0xFFD8405A, "netherite", 2800, 7.5, 12.0, 24, 5.0, 26, 85,
          T(("silentgear:renew", 3), ("silentgear:mighty", 1)), 1800,
          nugget="thaumadditions:adaminite_nugget", block="thaumadditions:adaminite_block", magic=10.0,
          cats=("metal", "endgame"))
    metal("mithminite", "Mithminite", "thaumadditions", 0xFFB04C80, "netherite", 3600, 9.0, 14.0, 26, 7.0, 30, 95,
          T(("silentgear:renew", 3), ("silentgear:stellar", 2), ("silentgear:void_ward", 1)), 2200, light=12,
          nugget="thaumadditions:mithminite_nugget", block="thaumadditions:mithminite_block", magic=12.0,
          cats=("metal", "endgame"))
    metal("arcane_silver", "Arcane Silver", "voidinspire", 0xFFC8D6F0, "iron", 650, 3.0, 9.0, 16, 0.5, 26, 45,
          T(("silentgear:holy", 2), ("silentgear:lustrous", 1)), 1000,
          nugget="voidinspire:arcane_silver_nugget", magic=6.0)
    metal("silverleaf", "Silverleaf", "voidinspire", 0xFFB8E0C0, "iron", 600, 2.5, 8.5, 15, 0.5, 24, 40,
          T(("silentgear:light", 1), ("silentgear:holy", 1)), 1000)
    metal("crimson_alloy", "Crimson Alloy", "voidinspire", 0xFFA02040, "diamond", 1500, 5.0, 9.0, 21, 2.5, 18, 65,
          T(("silentgear:jagged", 2), ("silentgear:cursed", 1)), 1400)
    metal("dream_metal", "Dream Metal", "voidinspire", 0xFFE0B8F0, "diamond", 1600, 4.5, 11.0, 20, 3.0, 26, 75,
          T(("silentgear:moonwalker", 1), ("silentgear:lustrous", 2)), 1500, tag="dream",
          ingot="voidinspire:dream_ingot")
    metal("charged_void_metal", "Charged Void Metal", "voidinspire", 0xFF5A3A8C, "netherite", 2600, 7.0, 12.0, 24,
          5.0, 22, 85, T(("silentgear:renew", 2), ("silentgear:accelerate", 2), ("silentgear:void_ward", 1)), 1800,
          light=10, ingot="voidinspire:charged_void_metal", cats=("metal", "endgame"))
    metal("crimson_metal", "Crimson Metal", "thaumaturgetechcompats", 0xFFB02828, "diamond", 1300, 5.0, 8.5, 20, 2.0,
          20, 60, T(("silentgear:jagged", 1), ("silentgear:cursed", 1)), 1300, tag="crimson",
          nugget="thaumaturgetechcompats:crimson_nugget", block="thaumaturgetechcompats:crimson_block")
    metal("fibric", "Fibric", "thaumaturgetechcompats", 0xFF6A4488, "iron", 800, 3.0, 8.0, 17, 1.0, 22, 45,
          T(("silentgear:flexible", 2), ("silentgear:bending", 1)), 1100,
          nugget="thaumaturgetechcompats:fibric_nugget", block="thaumaturgetechcompats:fibric_block")
    metal("rifting", "Rifting Metal", "thaumaturgetechcompats", 0xFF6A4AD0, "diamond", 1400, 4.5, 10.0, 19, 2.0, 24,
          65, T(("silentgear:void_ward", 1), ("silentgear:reach", 1)), 1400,
          nugget="thaumaturgetechcompats:rifting_nugget", block="thaumaturgetechcompats:rifting_block")
    metal("salis", "Salis Metal", "thaumaturgetechcompats", 0xFFD07AD0, "iron", 700, 3.0, 8.0, 16, 1.0, 26, 50,
          T(("silentgear:lucky", 1), ("silentgear:lustrous", 1)), 1100,
          nugget="thaumaturgetechcompats:salis_nugget", block="thaumaturgetechcompats:salis_block")
    gem("amber", "Amber", "thaumaturge", 0xFFF0A030, "stone", 250, 2.0, 6.0, 12, 0.0, 20, 25,
        T(("silentgear:light", 1), ("silentgear:organic", 1)), ["thaumaturge:amber"], tag="c:gems/amber")
    gem("primordial_pearl", "Primordial Pearl", "thaumaturge", 0xFFF0C0E0, "netherite", 3000, 7.0, 14.0, 24, 6.0, 30,
        95, T(("silentgear:renew", 3), ("silentgear:stellar", 2)), ["thaumaturge:primordial_pearl"], magic=12.0,
        cats=("gem", "endgame"))

    # ---------------------------------------------------------------- Mystical Agriculture and Agradditions
    for mid, name, color, tier, dur, atk, spd, armor, tough, ench, rarity, traits, temp in [
        ("inferium", "Inferium", 0xFF7DB82A, "iron", 500, 2.5, 6.5, 15, 0.5, 16, 30,
         T(("silentgear:organic", 1)), 900),
        ("prudentium", "Prudentium", 0xFF2AB86B, "iron", 900, 3.0, 7.5, 17, 1.0, 18, 40,
         T(("silentgear:organic", 1), ("silentgear:lucky", 1)), 1000),
        ("tertium", "Tertium", 0xFFE07A1E, "diamond", 1400, 4.0, 8.5, 20, 2.0, 20, 55,
         T(("silentgear:organic", 2), ("silentgear:lucky", 1)), 1200),
        ("imperium", "Imperium", 0xFF2A8EE0, "diamond", 2000, 5.0, 10.0, 22, 3.0, 22, 70,
         T(("silentgear:organic", 2), ("silentgear:fortunate", 1)), 1400),
        ("supremium", "Supremium", 0xFFE02A2A, "netherite", 2800, 7.0, 12.0, 24, 5.0, 24, 85,
         T(("silentgear:organic", 3), ("silentgear:fortunate", 2)), 1600),
        ("awakened_supremium", "Awakened Supremium", 0xFFFF5050, "netherite", 3600, 8.5, 14.0, 26, 7.0, 26, 95,
         T(("silentgear:organic", 3), ("silentgear:fortunate", 2), ("silentgear:renew", 1)), 2000),
        ("soulium", "Soulium", 0xFF6E4A2E, "iron", 700, 3.0, 7.0, 16, 1.0, 22, 50,
         T(("silentgear:holy", 1), ("silentgear:organic", 1)), 1100),
        ("prosperity", "Prosperity", 0xFFD8E8F0, "iron", 400, 2.0, 8.0, 14, 0.0, 28, 40,
         T(("silentgear:lucky", 2)), 900),
    ]:
        endgame = ("metal", "endgame") if tier == "netherite" else ("metal",)
        metal(mid, name, "mysticalagriculture", color, tier, dur, atk, spd, armor, tough, ench, rarity, traits, temp,
              ingot=f"mysticalagriculture:{mid}_ingot", nugget=f"mysticalagriculture:{mid}_nugget", cats=endgame)
    metal("insanium", "Insanium", "mysticalagradditions", 0xFF8A2AE0, "netherite", 4200, 9.5, 16.0, 27, 8.0, 28, 100,
          T(("silentgear:organic", 3), ("silentgear:fortunate", 3), ("silentgear:accelerate", 1)), 2400, light=12,
          ingot="mysticalagradditions:insanium_ingot", nugget="mysticalagradditions:insanium_nugget",
          cats=("metal", "endgame"))

    # ---------------------------------------------------------------- Occultism, Eidolon
    metal("iesnium", "Iesnium", "occultism", 0xFF5AC8E8, "diamond", 1800, 5.0, 11.0, 21, 3.0, 22, 75,
          T(("silentgear:accelerate", 1), ("silentgear:void_ward", 1)), 1600,
          ingot="occultism:iesnium_ingot", nugget="occultism:iesnium_nugget", raw="occultism:raw_iesnium")
    gem("spirit_attuned_gem", "Spirit Attuned Gem", "occultism", 0xFF7FD8C8, "diamond", 1000, 3.5, 10.0, 17, 1.0, 26,
        55, T(("silentgear:void_ward", 1), ("silentgear:lucky", 1)), ["occultism:spirit_attuned_gem"])
    # Eidolon: Repraised changed its namespace from eidolon to eidolon_repraised; both are listed
    GEM_TAGS["c:ingots/pewter"] = ["eidolon_repraised:pewter_ingot", "eidolon:pewter_ingot"]
    GEM_TAGS["c:ingots/arcane_gold"] = ["eidolon_repraised:arcane_gold_ingot", "eidolon:arcane_gold_ingot"]
    metal("pewter", "Pewter", None, 0xFF9AA0A8, "iron", 600, 3.0, 7.0, 16, 1.0, 20, 40,
          T(("silentgear:holy", 1), ("silentgear:malleable", 2)), 900)
    metal("arcane_gold", "Arcane Gold", None, 0xFFF0C850, "iron", 450, 2.5, 12.0, 14, 0.0, 30, 55,
          T(("silentgear:holy", 1), ("silentgear:brilliant", 1)), 1000, magic=6.0)
    gem("shadow_gem", "Shadow Gem", "eidolon_repraised", 0xFF7A50E0, "diamond", 1300, 4.5, 10.0, 19, 2.0, 24, 65,
        T(("silentgear:cursed", 1), ("silentgear:jagged", 1)),
        ["eidolon_repraised:shadow_gem", "eidolon:shadow_gem"])

    # ---------------------------------------------------------------- ProjectE and ProjectExpansion
    # Dark and Red Matter act as ingots: they melt, cast, and their parts are cast with Silent Gear Metalworks
    metal("dark_matter", "Dark Matter", "projecte", 0xFF1A1020, "netherite", 3200, 8.0, 14.0, 25, 7.0, 15, 90,
          T(("silentgear:mighty", 2), ("silentgear:hard", 2)), 2500, light=4,
          ingot="projecte:dark_matter", block="projecte:dark_matter_block", cats=("metal", "endgame"))
    metal("red_matter", "Red Matter", "projecte", 0xFFC01818, "allthemodium", 4500, 10.0, 17.0, 27, 9.0, 18, 100,
          T(("silentgear:mighty", 3), ("silentgear:accelerate", 2), ("silentgear:hard", 2)), 3000, light=12,
          ingot="projecte:red_matter", block="projecte:red_matter_block", cats=("metal", "endgame"))
    metal("ianthium", "Ianthium", "projectexpansion", 0xFF8A5AE0, "diamond", 1500, 4.5, 9.0, 20, 2.0, 18, 60,
          T(("silentgear:lucky", 1), ("silentgear:accelerate", 1)), 1400,
          nugget="projectexpansion:ianthium_nugget", block="projectexpansion:ianthium_block")

    # ---------------------------------------------------------------- Applied Energistics 2, Refined Storage
    gem("certus_quartz", "Certus Quartz", "ae2", 0xFFC8E8F8, "iron", 300, 2.5, 7.0, 13, 0.0, 14, 30,
        T(("silentgear:refractive", 1), ("silentgear:brittle", 1)), ["ae2:certus_quartz_crystal"])
    gem("charged_certus_quartz", "Charged Certus Quartz", "ae2", 0xFFE0F4FF, "iron", 400, 3.0, 8.0, 14, 0.0, 16, 40,
        T(("silentgear:refractive", 1), ("silentgear:lustrous", 1)), ["ae2:charged_certus_quartz_crystal"])
    gem("fluix", "Fluix", "ae2", 0xFF9A5AE0, "diamond", 900, 3.5, 9.0, 17, 1.0, 18, 55,
        T(("silentgear:refractive", 2), ("silentgear:lustrous", 1)), ["ae2:fluix_crystal"])
    metal("quartz_enriched_iron", "Quartz Enriched Iron", "refinedstorage", 0xFFD8D8E0, "iron", 600, 2.5, 7.0, 15,
          0.5, 16, 35, T(("silentgear:refractive", 1), ("silentgear:sturdy", 1)), 1000,
          ingot="refinedstorage:quartz_enriched_iron")
    metal("quartz_enriched_copper", "Quartz Enriched Copper", "refinedstorage", 0xFFE8A080, "stone", 350, 2.0, 6.5,
          13, 0.0, 16, 25, T(("silentgear:refractive", 1)), 900, ingot="refinedstorage:quartz_enriched_copper")

    # ---------------------------------------------------------------- Ender IO crystals, Malum
    for mid, name, color, tier, dur, atk, spd, armor, tough, ench, rarity, traits in [
        ("pulsating_crystal", "Pulsating Crystal", 0xFF7FE0A0, "iron", 600, 3.0, 8.5, 15, 0.5, 20, 45,
         T(("silentgear:accelerate", 1))),
        ("vibrant_crystal", "Vibrant Crystal", 0xFFA8F060, "diamond", 1000, 3.5, 9.5, 17, 1.0, 22, 55,
         T(("silentgear:accelerate", 1), ("silentgear:lustrous", 1))),
        ("ender_crystal", "Ender Crystal", 0xFF5AD0B0, "diamond", 1300, 4.0, 10.0, 18, 2.0, 22, 60,
         T(("silentgear:void_ward", 1), ("silentgear:reach", 1))),
        ("enticing_crystal", "Enticing Crystal", 0xFF6FE8C0, "iron", 600, 2.5, 8.0, 15, 0.5, 26, 50,
         T(("silentgear:lucky", 1), ("silentgear:brilliant", 1))),
        ("weather_crystal", "Weather Crystal", 0xFFB070E8, "diamond", 1100, 3.5, 9.0, 18, 1.5, 22, 60,
         T(("silentgear:aquatic", 1), ("silentgear:flutter", 1))),
        ("prescient_crystal", "Prescient Crystal", 0xFF60E0E8, "netherite", 2200, 6.0, 12.0, 22, 4.0, 26, 80,
         T(("silentgear:accelerate", 2), ("silentgear:lucky", 1))),
    ]:
        gem(mid, name, "enderio", color, tier, dur, atk, spd, armor, tough, ench, rarity, traits, [f"enderio:{mid}"])
    gem("cthonic_gold", "Cthonic Gold", "malum", 0xFFE8B040, "diamond", 1600, 5.0, 11.0, 20, 2.5, 24, 75,
        T(("silentgear:gold_digger", 1), ("silentgear:holy", 1)), ["malum:cthonic_gold"], magic=8.0)

    # ---------------------------------------------------------------- everything else the pack audit found
    metal("starmetal", "Starmetal", "astralsorcery", 0xFF3A50C8, "diamond", 1600, 4.5, 10.0, 20, 2.5, 24, 70,
          T(("silentgear:stellar", 2), ("silentgear:lustrous", 1)), 1500, light=10,
          raw="astralsorcery:raw_starmetal")
    gem("rock_crystal", "Rock Crystal", "astralsorcery", 0xFFF0F4F8, "iron", 600, 3.0, 8.5, 15, 0.5, 22, 45,
        T(("silentgear:stellar", 1), ("silentgear:refractive", 1)), ["astralsorcery:rock_crystal"])
    gem("celestial_crystal", "Celestial Crystal", "astralsorcery", 0xFFB8D0FF, "diamond", 1500, 4.5, 10.0, 20, 2.5, 26,
        70, T(("silentgear:stellar", 2), ("silentgear:lustrous", 1)), ["astralsorcery:celestial_crystal"])
    metal("demon_metal", "Demon Metal", "excessive_utilities", 0xFFD04020, "diamond", 1500, 5.5, 8.5, 21, 3.0, 22, 65,
          T(("silentgear:fiery", 1), ("silentgear:cursed", 1)), 1400, tag="demon",
          ingot="excessive_utilities:demon_ingot", nugget="excessive_utilities:demon_nugget")
    metal("enchanted_metal", "Enchanted Metal", "excessive_utilities", 0xFFA8D868, "iron", 500, 2.5, 9.0, 15, 0.0, 35,
          50, T(("silentgear:brilliant", 2)), 1000, tag="enchanted_metal",
          ingot="excessive_utilities:enchanted_ingot")
    metal("evil_infused_iron", "Evil Infused Iron", "excessive_utilities", 0xFF3A2030, "diamond", 1800, 6.0, 9.0, 22,
          3.0, 16, 70, T(("silentgear:cursed", 2), ("silentgear:mighty", 1)), 1500,
          ingot="excessive_utilities:evil_infused_iron_ingot", nugget="excessive_utilities:evil_infused_iron_nugget")
    metal("zeiton", "Zeiton", "timevortex", 0xFF4AB0D8, "diamond", 1400, 4.5, 9.5, 20, 2.0, 20, 60,
          T(("silentgear:accelerate", 1)), 1300, block="timevortex:zeiton_block")
    metal("zeiton_steel", "Zeiton Steel", "timevortex", 0xFF3A7090, "diamond", 2000, 5.5, 10.0, 22, 3.5, 18, 70,
          T(("silentgear:accelerate", 1), ("silentgear:sturdy", 1)), 1500, ingot="timevortex:zeiton_steel_ingot")
    metal("artronic_gold", "Artronic Gold", "timevortex", 0xFFF0C040, "iron", 500, 2.5, 13.0, 15, 0.0, 28, 55,
          T(("silentgear:accelerate", 2)), 1000, ingot="timevortex:artronic_gold_ingot")
    metal("dwarf_star_alloy", "Dwarf Star Alloy", "timevortex", 0xFFE8E0F8, "netherite", 3200, 8.0, 13.0, 25, 7.0, 20,
          90, T(("silentgear:hard", 2), ("silentgear:bastion", 1), ("silentgear:heavy", 1)), 2200, light=12,
          ingot="timevortex:dwarf_star_alloy_ingot", cats=("metal", "endgame"))
    gem("artron_crystal", "Artron Crystal", "timevortex", 0xFFF0D870, "iron", 700, 3.0, 9.0, 15, 0.5, 22, 50,
        T(("silentgear:accelerate", 1), ("silentgear:lustrous", 1)), ["timevortex:artron_crystal"])
    metal("chrome", "Chrome", "immersive_mechanical", 0xFFE0E8F0, "iron", 900, 3.0, 8.0, 18, 1.0, 14, 40,
          T(("silentgear:hard", 1), ("silentgear:refractive", 1)), 1300, nugget="immersive_mechanical:nugget_chrome")
    metal("nichrome", "Nichrome", "immersive_mechanical", 0xFFC8C0B0, "iron", 1000, 3.0, 7.5, 18, 1.5, 12, 45,
          T(("silentgear:heat_resistant", 1), ("silentgear:flame_ward", 1)), 1300,
          nugget="immersive_mechanical:nugget_nichrome")
    metal("wrought_iron", "Wrought Iron", "twilightforest", 0xFF6A6460, "iron", 450, 2.5, 6.0, 16, 0.5, 10, 25,
          T(("silentgear:heavy", 1), ("silentgear:sturdy", 1)), 1000)
    gem("black_quartz", "Black Quartz", "actuallyadditions", 0xFF2A2A30, "iron", 400, 3.0, 7.0, 14, 0.0, 14, 30,
        T(("silentgear:refractive", 1)), [], tag="c:gems/black_quartz")
    for mid, name, color, tier, dur, atk, spd, armor, tough, ench, rarity, traits in [
        ("restonia_crystal", "Restonia Crystal", 0xFFE02020, "iron", 600, 3.0, 9.0, 15, 0.5, 16, 40,
         T(("silentgear:accelerate", 1))),
        ("palis_crystal", "Palis Crystal", 0xFF2040E0, "iron", 500, 2.5, 8.0, 15, 0.5, 28, 40,
         T(("silentgear:brilliant", 1))),
        ("diamatine_crystal", "Diamatine Crystal", 0xFF60E8F0, "diamond", 1300, 4.0, 9.0, 20, 2.0, 18, 55,
         T(("silentgear:hard", 1))),
        ("void_crystal", "Void Crystal", 0xFF202028, "iron", 700, 3.5, 7.0, 16, 1.0, 14, 40,
         T(("silentgear:cursed", 1), ("silentgear:mighty", 1))),
        ("emeradic_crystal", "Emeradic Crystal", 0xFF20E060, "diamond", 1100, 3.5, 8.5, 19, 1.5, 24, 55,
         T(("silentgear:lucky", 1))),
        ("enori_crystal", "Enori Crystal", 0xFFE8E8F0, "iron", 800, 3.0, 8.0, 17, 1.0, 16, 40,
         T(("silentgear:sturdy", 1))),
    ]:
        gem(mid, name, "actuallyadditions", color, tier, dur, atk, spd, armor, tough, ench, rarity, traits,
            [f"actuallyadditions:{mid}"])
    gem("cinnabar", "Cinnabar", "alltheores", 0xFFD03030, "iron", 350, 2.5, 7.0, 13, 0.0, 16, 30,
        T(("silentgear:venom", 1)), [], tag="c:gems/cinnabar")
    gem("fluorite", "Fluorite", "alltheores", 0xFF70D0C0, "iron", 400, 2.5, 7.5, 14, 0.0, 20, 35,
        T(("silentgear:refractive", 1)), [], tag="c:gems/fluorite")
    gem("corrupted_arcane_crystal", "Corrupted Arcane Crystal", "forbidden_arcanus", 0xFF5B6EC0, "diamond", 1100, 4.0,
        10.0, 17, 1.5, 26, 65, T(("silentgear:cursed", 1), ("silentgear:brilliant", 1)), [],
        tag="c:gems/corrupted_arcane_crystal", magic=8.0)
    gem("dark_gem", "Dark Gem", "evilcraft", 0xFF302838, "iron", 600, 3.0, 7.5, 15, 0.5, 18, 40,
        T(("silentgear:cursed", 1), ("silentgear:void_ward", 1)), ["evilcraft:dark_gem"])
    for mid, name, color, traits in [
        ("topaz_shard", "Topaz Shard", 0xFF40C8F0, T(("silentgear:lustrous", 1))),
        ("citrine_shard", "Citrine Shard", 0xFFF0D040, T(("silentgear:brilliant", 1))),
        ("onyx_shard", "Onyx Shard", 0xFF303038, T(("silentgear:hard", 1))),
        ("moonstone_shard", "Moonstone Shard", 0xFFA8B8E8, T(("silentgear:moonwalker", 1))),
    ]:
        gem(mid, name, "pastel", color, "iron", 450, 2.5, 8.0, 14, 0.0, 22, 40, traits, [f"pastel:{mid}"],
            tag=f"silentcrossroads:gems/{mid}")
    gem("paltaeria", "Paltaeria", "pastel", 0xFF80E8D8, "diamond", 1300, 4.0, 11.0, 18, 1.5, 24, 65,
        T(("silentgear:flutter", 1), ("silentgear:light", 2)), ["pastel:paltaeria_gem"],
        tag="silentcrossroads:gems/paltaeria")
    gem("stratine", "Stratine", "pastel", 0xFFD84030, "diamond", 1600, 5.0, 9.0, 21, 3.0, 20, 65,
        T(("silentgear:heavy", 1), ("silentgear:fiery", 1)), ["pastel:stratine_gem"],
        tag="silentcrossroads:gems/stratine")
    gem("selenite", "Selenite", "hexerei", 0xFFF0F0E8, "iron", 350, 2.0, 8.0, 13, 0.0, 24, 35,
        T(("silentgear:moonwalker", 1), ("silentgear:holy", 1)), ["hexerei:selenite_shard"])
    for mid, name, color, tier, dur, atk, spd, armor, tough, rarity, traits in [
        ("blue_geode", "Blue Geode", 0xFF4080E8, "diamond", 1200, 4.0, 9.0, 19, 2.0, 55, T(("silentgear:aquatic", 1))),
        ("red_geode", "Red Geode", 0xFFE04040, "diamond", 1500, 5.0, 9.0, 20, 2.5, 60, T(("silentgear:fiery", 1))),
        ("purple_geode", "Purple Geode", 0xFFA050E0, "netherite", 2200, 6.0, 11.0, 22, 4.0, 75,
         T(("silentgear:void_ward", 1), ("silentgear:stellar", 1))),
    ]:
        gem(mid, name, "wyrmroost", color, tier, dur, atk, spd, armor, tough, 18, rarity, traits, [f"wyrmroost:{mid}"])
    gem("myalite_crystal", "Myalite Crystal", "quark", 0xFFC080F0, "iron", 450, 2.5, 8.0, 14, 0.0, 22, 40,
        T(("silentgear:refractive", 1), ("silentgear:lustrous", 1)), ["quark:myalite_crystal"])

    # Draconic Additions: the Chaos Heart, made from Draconic Evolution's chaos shards. Top tier, crafting table.
    gem("chaos_heart", "Chaos Heart", "draconicadditions", 0xFF8A1020, "vibranium", 5800, 11.5, 21.0, 28, 15.0, 30,
        100, T(("silentgear:mighty", 3), ("silentgear:void_ward", 1), ("silentgear:accelerate", 2)),
        ["draconicadditions:chaos_heart"], cats=("gem", "endgame"))

    # ---------------------------------------------------------------- 0.35: more of the pack's crafting materials
    SC = "silentcrossroads"
    metal("rogdorium", "Rogdorium", "undergarden", 0xFF6D8DA3, "iron", 700, 3.0, 7.0, 17, 1.0, 18, 45,
          T(("silentgear:sturdy", 1), ("silentgear:malleable", 1)), 1100)
    metal("relic_gold", "Relic Gold", "companions", 0xFFD2BA2F, "iron", 350, 2.0, 12.0, 12, 0.0, 30, 50,
          T(("silentgear:gold_digger", 1), ("silentgear:brilliant", 1)), 1000, ingot="companions:relic_gold")
    metal("hop_graphite", "HOP Graphite", "immersiveengineering", 0xFF2E2E2E, "iron", 400, 2.0, 7.0, 13, 0.5, 14, 35,
          T(("silentgear:light", 2), ("silentgear:flexible", 1)), 1200)
    # Malum's crafting gems (their Malum attribute traits are given in traits.py)
    gem("blazing_quartz", "Blazing Quartz", "malum", 0xFFFAB73E, "iron", 450, 3.0, 8.0, 14, 0.5, 20, 45,
        T(("silentgear:fiery", 1), ("silentgear:lustrous", 1)), ["malum:blazing_quartz"])
    gem("refined_soulstone", "Refined Soulstone", "malum", 0xFF704172, "iron", 500, 3.0, 7.5, 15, 1.0, 22, 45,
        T(("silentgear:lustrous", 1), (f"{SC}:weakening", 1)), ["malum:refined_soulstone"])
    gem("raw_brilliance", "Brilliance", "malum", 0xFF5E8080, "iron", 400, 2.5, 8.0, 14, 0.5, 28, 50,
        T(("silentgear:lucky", 1), ("silentgear:brilliant", 1)), ["malum:raw_brilliance"])
    gem("quicksilver", "Quicksilver", "thaumaturge", 0xFFD5D5F9, "iron", 400, 2.5, 10.0, 13, 0.5, 26, 50,
        T(("silentgear:accelerate", 1), ("silentgear:light", 1)), ["thaumaturge:quicksilver"], tag="c:gems/quicksilver")
    gem("resonating_gem", "Resonating Gem", "astralsorcery", 0xFF1D4E7A, "diamond", 1300, 4.5, 10.0, 19, 2.0, 24, 60,
        T(("silentgear:stellar", 1), ("silentgear:refractive", 1)), ["astralsorcery:resonating_gem"])
    gem("soul_shard", "Soul Shard", "eidolon_repraised", 0xFFA86EC7, "iron", 450, 3.0, 7.5, 14, 0.5, 22, 40,
        T(("silentgear:cursed", 1), (f"{SC}:weakening", 1)), ["eidolon_repraised:soul_shard"])
    gem("bismuth_crystal", "Bismuth Crystal", "pastel", 0xFF535A8F, "diamond", 1100, 4.0, 9.5, 19, 2.0, 22, 55,
        T(("silentgear:refractive", 1), ("silentgear:lustrous", 1)), ["pastel:bismuth_crystal"])
    gem("luminous_crystal", "Luminous Crystal", "apotheosis", 0xFF6D61F8, "diamond", 1000, 3.5, 10.0, 18, 1.5, 30, 60,
        T(("silentgear:lustrous", 2), ("silentgear:lucky", 1)), ["apotheosis:luminous_crystal_shard"])
    gem("uraninite", "Uraninite", "powah", 0xFF04A74E, "iron", 600, 3.5, 7.5, 15, 1.0, 16, 45,
        T(("silentgear:accelerate", 1), ("silentgear:jagged", 1)), ["powah:uraninite"])

    # ---------------------------------------------------------------- 0.36: Born in Chaos and Aquaculture 2
    metal("dark_metal", "Dark Metal", "born_in_chaos_v1", 0xFF73727D, "diamond", 1100, 4.0, 8.5, 19, 2.0, 12, 50,
          T(("silentgear:hard", 1), ("silentgear:sturdy", 1)), 1350, ingot="born_in_chaos_v1:dark_metal_ingot",
          nugget="born_in_chaos_v1:dark_metal_nugget", block="born_in_chaos_v1:dark_metal_block")
    # Neptunium: Aquaculture's treasure metal, a little better than diamond (its tools: 2500 uses)
    # 0.37: gems from mods we already support
    gem("sapphire", "Sapphire", "iceandfire", 0xFF528BC0, "diamond", 1400, 3.5, 9.5, 18, 2.0, 18, 55,
        T(("silentgear:lustrous", 2)), ["iceandfire:sapphire_gem"])
    gem("crimson_gem", "Crimson Gem", "eidolon_repraised", 0xFFB0283A, "diamond", 1100, 4.0, 9.0, 17, 1.5, 24, 55,
        T(("silentgear:cursed", 1), ("silentgear:lustrous", 1)), ["eidolon_repraised:crimson_gem"])
    # Dragons of Berk: an End ore that upgrades its Gronckle Iron tools
    metal("belzium", "Belzium", "dragonsofberk", 0xFF695694, "netherite", 2000, 5.0, 10.5, 21, 3.5, 16, 70,
          T(("silentgear:hard", 2), ("silentgear:sturdy", 1)), 1500, ingot="dragonsofberk:belzium",
          block="dragonsofberk:belzium_block")
    metal("neptunium", "Neptunium", "aquaculture", 0xFF1CD8A5, "diamond", 1700, 4.5, 10.0, 21, 3.0, 16, 65,
          T(("silentgear:aquatic", 1), ("silentgear:swift_swim", 1)), 1300,
          nugget="aquaculture:neptunium_nugget", block="aquaculture:neptunium_block")

    # Wyrmroost platinum is untagged; joining it to c:ingots/platinum lets the existing platinum material use it
    GEM_TAGS["c:ingots/platinum"] = ["wyrmroost:platinum_ingot"]
    GEM_TAGS["c:storage_blocks/platinum"] = ["wyrmroost:platinum_block"]

    # 0.38: eighteen new mods (tools/compat_038.py)
    import compat_038
    compat_038.mains(metal, gem, T, GEM_TAGS)
    # 0.39: twenty new mods (tools/compat_039.py)
    import compat_039
    compat_039.mains(metal, gem, T, GEM_TAGS)

    for mid, spec in A:
        assert mid not in MATERIALS, mid
        MATERIALS[mid] = spec
    return [mid for mid, _ in A]
