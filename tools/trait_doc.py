"""Prints the trait doc tables from tools/traits.py, grouped like the doc: python3 tools/trait_doc.py"""
import glob
import json
import os

HERE = os.path.dirname(__file__)
ns = {"__file__": os.path.join(HERE, "traits.py"), "__name__": "doc"}
exec(open(os.path.join(HERE, "traits.py")).read(), ns)
TRAITS, ASSIGN, PLANNED = ns["TRAITS"], ns["ASSIGN"], ns["PLANNED"]
R = os.path.join(HERE, "..", "src", "main", "resources")
lang = json.load(open(os.path.join(R, "assets/silentcrossroads/lang/en_us.json")))

import sys
sys.path.insert(0, HERE)
from mod_names import MOD_NAMES, SECTIONS  # noqa: E402
sys.path.insert(0, HERE)
from alloy_defs import ALLOYS
ALLOY_MODS = {a.id: " + ".join(MOD_NAMES.get(m, m) for m in a.mods) for a in ALLOYS}
PART_NAMES = {"rod": "handle", "binding": "binding", "grip": "grip", "lining": "lining", "coating": "coating",
              "tip": "tip", "fletching": "fletching", "cord": "bow string"}
EFFECT_HOOK = {
    "silentcrossroads:conditional_damage": "damage", "silentcrossroads:conditional_repair": "repair",
    "silentcrossroads:conditional_wielder_effect": "effect", "silentcrossroads:damage_reduction": "defence",
}


def mod_of(mid):
    mat = json.load(open(os.path.join(R, f"data/silentcrossroads/silentgear_materials/{mid}.json")))
    ing = mat["crafting"]["ingredient"]
    tag = ing.get("tag", "") if isinstance(ing, dict) else ""
    path = os.path.join(R, "data", *tag.split(":", 1)[0:1], "tags/item", tag.split(":", 1)[1] + ".json") if tag else ""
    if path and os.path.exists(path):
        vals = json.load(open(path))["values"]
        for v in vals:
            i = v["id"] if isinstance(v, dict) else v
            if not i.startswith("#"):
                return i.split(":")[0]
    known = {"source_gem": "ars_nouveau", "carminite": "twilightforest", "fiery_ingot": "twilightforest",
             "ironwood_ingot": "twilightforest", "knightly_ingot": "twilightforest", "steeleaf_ingot": "twilightforest",
             "ignitium": "cataclysm", "witherite": "cataclysm", "treated_wood": "immersiveengineering",
             "plastic": "mekanism", "prismarine_rod": "minecraft", "netherite_rod": "minecraft", "rope": "c",
             "pewter": "eidolon_repraised", "arcane_gold": "eidolon_repraised", "fluix": "ae2",
             "certus_quartz": "ae2", "charged_certus_quartz": "ae2",
             "allthemodium": "allthemodium", "vibranium": "allthemodium", "unobtainium": "allthemodium",
             "vibranium_allthemodium_alloy": "allthemodium", "unobtainium_allthemodium_alloy": "allthemodium",
             "unobtainium_vibranium_alloy": "allthemodium", "arcane_crystal": "forbidden_arcanus",
             "corrupted_arcane_crystal": "forbidden_arcanus", "deorum": "forbidden_arcanus",
             "obsidiansteel": "forbidden_arcanus", "arcane_silver": "voidinspire", "crimson_alloy": "voidinspire",
             "silverleaf": "voidinspire", "black_quartz": "actuallyadditions", "chrome": "immersive_mechanical",
             "nichrome": "immersive_mechanical", "cinnabar": "alltheores", "fluorite": "alltheores",
             "iridium": "alltheores", "constantan": "alltheores", "conductive_alloy": "enderio",
             "end_steel": "enderio", "dark_steel": "enderio", "soularium": "enderio", "pulsating_alloy": "enderio",
             "vibrant_alloy": "enderio", "energetic_alloy": "enderio", "starmetal": "astralsorcery",
             "draconium": "draconicevolution", "awakened_draconium": "draconicevolution",
             "thaumium": "thaumaturge", "void_metal": "thaumaturge", "wrought_iron": "twilightforest"}
    if mid in known:
        return known[mid]
    for key in ("ingots", "gems", "storage_blocks"):
        p = os.path.join(R, f"data/c/tags/item/{key}/{tag.split('/')[-1]}.json") if tag else ""
        if p and os.path.exists(p):
            return json.load(open(p))["values"][0]["id"].split(":")[0]
    return tag.split(":")[0] if tag else "?"


TARGET_NAMES = {"nether_mobs": "Nether mobs", "end_mobs": "End mobs", "chaos_guardian": "Chaos Guardian",
                "ender_guardian": "Ender Guardian", "netherite_monstrosity": "Netherite Monstrosity",
                "harbinger": "the Harbinger", "ignis": "Ignis", "ancient_remnant": "Ancient Remnant",
                "cataclysm_undead": "Cataclysm undead", "knight_phantoms": "Knight Phantoms", "piglich": "the Piglich",
                "void_worm": "Void Worm", "fire_immune": "fire-immune mobs", "crimson_cult": "crimson cult",
                "ice_creatures": "ice creatures", "fire_creatures": "fire creatures", "vengeance_spirits": "vengeance spirits"}
CONDITION_NAMES = {"in_nether": "in the Nether", "in_end": "in the End", "open_sky_night": "open sky at night"}


def hook(tid):
    if ":" in tid:
        return "Silent Gear's own trait"
    t = TRAITS[tid]
    hooks = {"energy_storage": "Forge Energy", "energy_strike": "Forge Energy", "energy_effect": "Forge Energy",
             "energy_shield": "Forge Energy", "aura_repair": "Thaumaturge vis aura",
             "aureal_kill": "Forbidden Arcanus Aureal", "aureal_regen": "Forbidden Arcanus Aureal",
             "aureal_strike": "Forbidden Arcanus Aureal", "emc_kill": "ProjectE EMC",
             "area_mine": "Area mining; ProjectE Klein Stars", "soul_vial": "Ender IO Soul Vials",
             "travel_link": "Ender IO Travel Anchors", "xp_bonus": "Liquid XP tanks",
             "soul_jar": "Mystical Agriculture Soul Jars", "essence_harvest": "Mystical Agriculture crops",
             "blood_fill": "EvilCraft blood", "soul_shard": "Eidolon soul shards",
             "constellation": "Astral Sorcery attunement", "familiar_boost": "Occultism familiars",
             "linked_storage": "AE2 / RS interface (any storage)", "time_warp": "Block and machine ticks",
             "drops_to_inventory": "Block drops", "mine_streak": "Mining", "kill_effect": "Kills",
             "blink": "Sneak-jump", "primal_aspects": "On hit", "overcharge": "On hit", "mimic": "Other traits"}
    for e in t["effects"]:
        if e["type"] == "silentcrossroads:mod_hook":
            return hooks.get(e["hook"], "\u2014")
        if e["type"] == "silentgear:number_property_modifier":
            return "Gear stats"
    if t["mod"]:
        kinds = {"silentgear:attribute": "attribute", "silentgear:cancel_effects": "effects",
                 "silentgear:target_effect": "effect", "silentcrossroads:conditional_wielder_effect": "effect"}
        k = next((kinds[e["type"]] for e in t["effects"] if e["type"] in kinds and t["mod"] + ":" in json.dumps(e)),
                 "effects")
        return f"{MOD_NAMES.get(t['mod'], t['mod'])} {k}"
    for e in t["effects"]:
        tag = e.get("target_tag") or e.get("attacker_tag")
        if tag and tag.startswith("silentcrossroads:"):
            name = tag.split(":")[1]
            return "Targets: " + TARGET_NAMES.get(name, name.replace("_", " "))
        cond = e.get("condition", {})
        c = cond.get("kind")
        if c in ("on_block", "near_block"):
            return "Condition: " + ("on " if c == "on_block" else "near ") + cond["block_tag"].split(":")[1]
        if c and c != "always":
            return "Condition: " + CONDITION_NAMES.get(c, c.replace("_", " "))
    return "—"


rows = {s: [] for s in SECTIONS}
for f in sorted(glob.glob(os.path.join(R, "data/silentcrossroads/silentgear_materials/*.json"))):
    mid = os.path.basename(f)[:-5]
    mod = ALLOY_MODS.get(mid) or mod_of(mid)
    section = "Crossroads alloys" if mid in ALLOY_MODS else next((s for s, mods in SECTIONS.items() if mod in mods), "Creatures, nature and vanilla")
    name = lang.get(f"material.silentcrossroads.{mid}", mid)
    mat = json.load(open(f))
    for tid, _hint, part, _fixed in ASSIGN.get(mid, []):
        full = tid if ":" in tid else f"silentcrossroads:{tid}"
        prop = mat["properties"].get(f"silentgear:{part}" if part else "silentgear:main") \
            or next(iter(mat["properties"].values()))
        lvl = next((t["level"] for t in prop.get("traits", []) if t["trait"] == full), "?")
        sigs = {x if ":" in x else f"silentcrossroads:{x}" for x, *_ in ASSIGN.get(mid, [])}
        others = ", ".join(f"{t['trait'].split(':')[1].replace('_', ' ').title()} {t['level']}"
                           for t in prop.get("traits", []) if t["trait"] not in sigs) or "\u2014"
        tname = lang.get(f"trait.silentcrossroads.{tid}", tid.split(":")[-1].replace("_", " ").title()) if ":" not in tid \
            else tid.split(":")[1].title()
        desc = TRAITS[tid]["desc"] if tid in TRAITS else {"silentgear:magmatic": "Auto-smelts drops",
                                                          "silentgear:fiery": "Sets targets on fire"}[tid]
        where = f" ({PART_NAMES[part]})" if part else ""
        rows[section].append(f"| {name}{where} | {MOD_NAMES.get(mod, mod)} | {tname} | {hook(tid)} | {desc} | {lvl} | {others} |")
    if mid in PLANNED:
        tname, hk, desc = PLANNED[mid]
        rows[section].append(f"| {name} | {MOD_NAMES.get(mod, mod)} | {tname} | {hk} | {desc} | — | Planned |")

for s, rs in rows.items():
    with open(f"/tmp/doc_{s.split()[0].lower().strip(',')}.md", "w") as out:
        out.write("| Material | Mod | Trait | Hooks into | What it does | Lv | Other traits |\n| --- | --- | --- | --- | --- | --- | --- |\n")
        out.write("\n".join(sorted(rs, key=lambda r: (r.split("|")[2], r.split("|")[1]))) + "\n")
    print(s, len(rs))
