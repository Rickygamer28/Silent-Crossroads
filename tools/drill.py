"""Data for the drill (DrillSetup.java): its recipes, models, tags and names.

- the drill head: a blueprint (or template) and four main materials, like Silent Gear's other heads; Silent Gear
  Metalworks casts it too (tools/casts.py adds the Drill Head Cast) and the Gear Forge makes it from a blueprint
- the drill body: its blueprint (or template) and two of any rod material; it's the drill's rod-type part
- the drill, shapeless: a drill head, a drill body and a battery (any item in silentcrossroads:drill_batteries: Forge
  Energy items and blocks of the mods Silent Crossroads supports); a drill and a battery swaps it, a drill alone gives
  its battery back
- upgrade modules (speed, efficiency, area, capacity): iron round a tech component of a supported mod; a drill and a
  module crafted together installs it
- tips, coatings and upgrades go on in the smithing table as on Silent Gear's tools; salvaging takes it apart

Run: python3 tools/drill.py
"""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main", "resources")
NS, SG = "silentcrossroads", "silentgear"
HEAD_MATERIALS = 4

# Forge Energy items and blocks of supported mods (read from their jars). Items without an energy capability are
# skipped by the recipe, so a pack can add any battery to the tag.
BATTERIES = [
    *(f"powah:battery_{t}" for t in ("starter", "basic", "hardened", "blazing", "niotic", "spirited", "nitro")),
    *(f"powah:energy_cell_{t}" for t in ("starter", "basic", "hardened", "blazing", "niotic", "spirited", "nitro")),
    "mekanism:energy_tablet",
    *(f"mekanism:{t}_energy_cube" for t in ("basic", "advanced", "elite", "ultimate")),
    "draconicevolution:wyvern_capacitor", "draconicevolution:draconic_capacitor", "draconicevolution:chaotic_capacitor",
    *(f"actuallyadditions:{t}_battery" for t in ("single", "double", "triple", "quadruple", "quintuple")),
    *(f"enderio:{t}_capacitor_bank" for t in ("basic", "advanced", "vibrant")),
    "oritech:basic_battery", "oritech:advanced_battery",
    "immersiveengineering:capacitor_lv", "immersiveengineering:capacitor_mv", "immersiveengineering:capacitor_hv",
    *(f"fluxnetworks:{t}_flux_storage" for t in ("basic", "herculean", "gargantuan")),
    *(f"allthemodium:{t}_capacitor" for t in ("allthemodium", "vibranium", "unobtainium")),
]


def write(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


BODY_MATERIALS = 2

# tech components of the supported mods (read from their jars) that go in the middle of a module
CORES = ["mekanism:basic_control_circuit", "powah:capacitor_basic", "enderio:basic_capacitor",
         "actuallyadditions:basic_coil", "immersiveengineering:component_electronic", "ae2:logic_processor",
         "refinedstorage:basic_processor", "draconicevolution:draconium_core", "oritech:processing_unit",
         "fluxnetworks:flux_core", "minecraft:redstone_block"]
ADVANCED_CORES = ["mekanism:advanced_control_circuit", "mekanism:elite_control_circuit",
                  "mekanism:ultimate_control_circuit", "powah:capacitor_hardened", "powah:capacitor_blazing",
                  "powah:capacitor_niotic", "enderio:double_layer_capacitor", "enderio:octadic_capacitor",
                  "actuallyadditions:advanced_coil", "immersiveengineering:component_electronic_adv",
                  "ae2:engineering_processor", "ae2:calculation_processor", "refinedstorage:advanced_processor",
                  "draconicevolution:wyvern_core", "minecraft:diamond_block"]
_I = {"tag": "c:ingots/iron"}
_CORE = {"tag": f"{NS}:drill_module_cores"}
MODULES = {
    "speed": (["IRI", "SCS", "IRI"], {"I": _I, "R": {"tag": "c:dusts/redstone"}, "S": {"item": "minecraft:sugar"}, "C": _CORE}),
    "efficiency": (["IGI", "LCL", "IGI"], {"I": _I, "G": {"tag": "c:dusts/glowstone"}, "L": {"tag": "c:gems/lapis"}, "C": _CORE}),
    "capacity": (["IRI", "QCQ", "IRI"], {"I": _I, "R": {"tag": "c:dusts/redstone"}, "Q": {"tag": "c:gems/quartz"}, "C": _CORE}),
    "area": (["IPI", "DCD", "IPI"], {"I": _I, "P": {"item": "minecraft:piston"}, "D": {"tag": "c:gems/diamond"},
                                    "C": {"tag": f"{NS}:drill_module_advanced_cores"}}),
    # Silk Touch and Fortune cost like the enchantments are worth: an advanced core and gems
    "silk_touch": (["IEI", "SCS", "IEI"], {"I": _I, "E": {"tag": "c:gems/emerald"}, "S": {"tag": "c:strings"},
                                          "C": {"tag": f"{NS}:drill_module_advanced_cores"}}),
    "fortune": (["IGI", "LCL", "IGI"], {"I": _I, "G": {"tag": "c:ingots/gold"}, "L": {"tag": "c:storage_blocks/lapis"},
                                       "C": {"tag": f"{NS}:drill_module_advanced_cores"}}),
    "auto_smelt": (["IBI", "FCF", "IBI"], {"I": _I, "B": {"item": "minecraft:blaze_powder"}, "F": {"item": "minecraft:furnace"}, "C": _CORE}),
    "void": (["IOI", "ECE", "IOI"], {"I": _I, "O": {"tag": "c:obsidians"}, "E": {"tag": "c:ender_pearls"}, "C": _CORE}),
    "torch": (["ITI", "GCG", "ITI"], {"I": _I, "T": {"item": "minecraft:torch"}, "G": {"tag": "c:dusts/glowstone"}, "C": _CORE}),
}
# what the Void module deletes (packs can add to the tag)
VOID_ITEMS = ["#c:cobblestones", "minecraft:cobbled_deepslate", "minecraft:dirt", "minecraft:netherrack", "minecraft:granite",
              "minecraft:diorite", "minecraft:andesite", "minecraft:tuff", "minecraft:calcite", "minecraft:blackstone"]


def body_material():
    return {"type": f"{SG}:material", "gear_type": f"{NS}:drill", "part_type": f"{SG}:rod"}


def body_blueprint():
    return {"type": f"{SG}:blueprint", "gear_type": f"{NS}:drill", "part_type": f"{SG}:rod"}


def material():
    return {"type": f"{SG}:material", "gear_type": f"{NS}:drill", "part_type": f"{SG}:main"}


def blueprint():
    return {"type": f"{SG}:blueprint", "gear_type": f"{NS}:drill", "part_type": f"{SG}:main"}


def main():
    r = f"data/{NS}/recipe/drill"
    write(f"{r}/drill_head.json", {"type": f"{SG}:compound_part", "category": "equipment",
                                   "ingredients": [blueprint()] + [material()] * HEAD_MATERIALS,
                                   "result": {"count": 1, "id": f"{NS}:drill_head"}})
    for stale in ("drill.json", "drill_quick.json"):   # the old head + rod recipes: a battery is needed now
        if os.path.exists(os.path.join(ROOT, r, stale)):
            os.remove(os.path.join(ROOT, r, stale))
    write(f"{r}/drill_assembly.json", {"type": f"{NS}:drill_assembly", "category": "equipment"})
    write(f"{r}/drill_module.json", {"type": f"{NS}:drill_module", "category": "equipment"})
    # blueprint + two rods where a rod can be a ready-made one like a blaze rod (DrillBodyRecipe)
    write(f"{r}/drill_body_rods.json", {"type": f"{NS}:drill_body_rods", "category": "equipment"})
    # the drill body: its blueprint and two of any rod material (it's a rod-type part of the drill)
    write(f"{r}/drill_body.json", {"type": f"{SG}:compound_part", "category": "equipment",
                                   "ingredients": [body_blueprint()] + [body_material()] * BODY_MATERIALS,
                                   "result": {"count": 1, "id": f"{NS}:drill_body"}})
    for kind, tag in (("blueprint", f"{SG}:blueprint_paper"), ("template", f"{SG}:template_boards")):
        write(f"{r}/drill_body_{kind}.json", {"type": "minecraft:crafting_shaped", "category": "misc",
                                              "group": f"{SG}:blueprints/drill_body",
                                              "key": {"#": {"tag": tag}, "/": {"tag": "c:rods/wooden"}},
                                              "pattern": ["#/#", "###", "#/#"],
                                              "result": {"count": 1, "id": f"{NS}:drill_body_{kind}"}})
    # upgrade modules: iron round a tech component of any supported mod (vanilla fallbacks in the tags)
    write(f"data/{NS}/tags/item/drill_module_cores.json",
          {"replace": False, "values": [{"id": i, "required": False} for i in CORES]})
    write(f"data/{NS}/tags/item/drill_module_advanced_cores.json",
          {"replace": False, "values": [{"id": i, "required": False} for i in ADVANCED_CORES]})
    write(f"data/{NS}/tags/item/drill_void.json", {"replace": False, "values": VOID_ITEMS})
    for module, (pattern, key) in MODULES.items():
        write(f"{r}/drill_module_{module}.json", {"type": "minecraft:crafting_shaped", "category": "equipment",
                                                  "key": key, "pattern": pattern,
                                                  "result": {"count": 1, "id": f"{NS}:drill_module_{module}"}})
    for kind, tag in (("blueprint", f"{SG}:blueprint_paper"), ("template", f"{SG}:template_boards")):
        write(f"{r}/drill_{kind}.json", {"type": "minecraft:crafting_shaped", "category": "misc",
                                         "group": f"{SG}:blueprints/drill",
                                         "key": {"#": {"tag": tag}, "/": {"tag": "c:rods/wooden"}},
                                         "pattern": [" ##", "##/", " ##"],
                                         "result": {"count": 1, "id": f"{NS}:drill_{kind}"}})
    write(f"{r}/drill_battery.json", {"type": f"{NS}:drill_battery", "category": "equipment"})
    write(f"{r}/drill_coating.json", {"type": f"{SG}:smithing/coating",
                                      "addition": {"type": f"{SG}:material", "gear_type": f"{SG}:tool",
                                                   "part_type": f"{SG}:coating"},
                                      "gear": {"id": f"{NS}:drill"},
                                      "template": {"item": f"{SG}:coating_smithing_template"}})
    write(f"{r}/drill_upgrade.json", {"type": f"{SG}:smithing/upgrade",
                                      "addition": {"type": f"{SG}:part_type", "part_type": f"{SG}:misc_upgrade"},
                                      "gear": {"id": f"{NS}:drill"}, "template": {"item": "minecraft:stick"}})
    write(f"{r}/drill_salvaging.json", {"type": f"{SG}:salvaging/gear", "ingredient": {"item": f"{NS}:drill"}})

    # Silent Gear part definitions: the head is the drill's main part, the body its rod
    write(f"data/{NS}/silentgear_parts/drill_head.json", {
        "type": f"{SG}:core", "crafting": {"can_salvage": True, "gear_type_blacklist": [],
                                           "ingredient": {"item": f"{NS}:drill_head"}},
        "display": {"name": {"translate": f"item.{NS}.drill_head"}, "name_prefix": ""},
        "gear_type": f"{NS}:drill", "part_type": f"{SG}:main",
        "properties": {"attack_damage": {"operation": "ADD", "value": 1.0},
                       "attack_speed": {"operation": "ADD", "value": 1.2}, "repair_efficiency": 1.0}})
    write(f"data/{NS}/silentgear_parts/drill_body.json", {
        "type": f"{SG}:core", "crafting": {"can_salvage": True, "gear_type_blacklist": [],
                                           "ingredient": {"item": f"{NS}:drill_body"}},
        "display": {"name": {"translate": f"item.{NS}.drill_body"}, "name_prefix": ""},
        "gear_type": f"{NS}:drill", "part_type": f"{SG}:rod", "properties": {}})

    # what it mines, what it is, what can power it
    write(f"data/{NS}/tags/block/mineable/drill.json",
          {"replace": False, "values": ["#minecraft:mineable/pickaxe", "#minecraft:mineable/shovel"]})
    write(f"data/{NS}/tags/item/drill_batteries.json",
          {"replace": False, "values": [{"id": b, "required": False} for b in BATTERIES]})
    for tag in ("minecraft:pickaxes", "minecraft:shovels", "minecraft:enchantable/mining",
                "minecraft:enchantable/mining_loot", "minecraft:enchantable/durability", "c:tools/mining_tool"):
        ns, path = tag.split(":")
        write(f"data/{ns}/tags/item/{path}.json", {"replace": False, "values": [f"{NS}:drill"]})

    # models: the drill head icon (tinted by its material) and the blueprints
    m = f"assets/{NS}/models/item"
    # the drill's own model is 3D, made by tools/art/drill_art.py
    write(f"{m}/drill_head.json", {"parent": "minecraft:item/generated",
                                   "textures": {"layer0": f"{NS}:item/drill/head", "layer1": f"{SG}:item/part_marker"}})
    write(f"{m}/drill_body.json", {"parent": "minecraft:item/generated",
                                   "textures": {"layer0": f"{NS}:item/drill/body_icon", "layer1": f"{SG}:item/part_marker"}})
    for kind in ("blueprint", "template"):
        write(f"{m}/drill_body_{kind}.json", {"parent": "minecraft:item/generated",
                                              "textures": {"layer0": f"{SG}:item/{kind}",
                                                           "layer1": f"{NS}:item/blueprint_drill_body"}})
    for module in MODULES:
        write(f"{m}/drill_module_{module}.json", {"parent": "minecraft:item/generated",
                                                   "textures": {"layer0": f"{NS}:item/drill/module_{module}"}})
    for kind in ("blueprint", "template"):
        write(f"{m}/drill_{kind}.json", {"parent": "minecraft:item/generated",
                                         "textures": {"layer0": f"{SG}:item/{kind}", "layer1": f"{NS}:item/blueprint_drill"}})

    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    lang.update({
        f"item.{NS}.drill": "Drill",
        # Silent Gear names gear and parts "<material> <thing>" from these
        f"item.{NS}.drill.nameProper": "%s Drill",
        f"item.{NS}.drill_head.nameProper": "%s Drill Head",
        f"item.{NS}.drill_body.nameProper": "%s Drill Body",
        f"tooltip.{NS}.battery.capacity": "Drill battery: holds %s FE",
        f"tooltip.{NS}.battery.empty": "Drill battery, but it holds no energy yet",
        f"tooltip.{NS}.battery.draconic": "Install Energy modules in it first",
        f"item.{NS}.drill_head": "Drill Head",
        f"item.{NS}.drill_blueprint": "Drill Blueprint",
        f"item.{NS}.drill_template": "Drill Template",
        f"gearType.{NS}.drill": "Drill",
        f"tooltip.{NS}.drill.battery": "Battery: %s",
        f"tooltip.{NS}.drill.no_battery": "No battery: craft it with a battery (Mekanism, Draconic Evolution, Powah...)",
        f"item.{NS}.drill_body": "Drill Body",
        f"item.{NS}.drill_body_blueprint": "Drill Body Blueprint",
        f"item.{NS}.drill_body_template": "Drill Body Template",
        f"item.{NS}.drill_module_speed": "Drill Speed Module",
        f"item.{NS}.drill_module_efficiency": "Drill Efficiency Module",
        f"item.{NS}.drill_module_area": "Drill Area Module",
        f"item.{NS}.drill_module_capacity": "Drill Capacity Module",
        f"item.{NS}.drill_module_speed.desc": "+25% mining speed per level",
        f"item.{NS}.drill_module_efficiency.desc": "20% less energy per block per level",
        f"item.{NS}.drill_module_area.desc": "Unlocks 5x5 area mining",
        f"item.{NS}.drill_module_capacity.desc": "Holds 50% more energy than its battery per level",
        f"hud.{NS}.drill.inventory": "To inventory",
        f"hud.{NS}.drill.ground": "Drops",
        f"hud.{NS}.drill.silk": "Silk Touch",
        f"hud.{NS}.drill.fortune": "Fortune %s",
        f"hud.{NS}.drill.smelt": "Smelt",
        f"hud.{NS}.drill.void": "Void",
        f"hud.{NS}.drill.no_battery": "No battery",
        f"item.{NS}.drill_module_silk_touch": "Drill Silk Touch Module",
        f"item.{NS}.drill_module_fortune": "Drill Fortune Module",
        f"item.{NS}.drill_module_auto_smelt": "Drill Auto-smelt Module",
        f"item.{NS}.drill_module_void": "Drill Void Module",
        f"item.{NS}.drill_module_torch": "Drill Torch Module",
        f"item.{NS}.drill_module_silk_touch.desc": "Blocks drop themselves, like Silk Touch (not with Fortune)",
        f"item.{NS}.drill_module_fortune.desc": "Fortune I, II, III on what it mines (not with Silk Touch)",
        f"item.{NS}.drill_module_auto_smelt.desc": "Ores and raw ores come out smelted",
        f"item.{NS}.drill_module_void.desc": "Deletes cobblestone, dirt, netherrack and other junk stone",
        f"item.{NS}.drill_module_torch.desc": "Places a torch from your inventory at your feet where it's dark underground",
        f"tooltip.{NS}.drill_module.max": "Up to level %s",
        f"tooltip.{NS}.drill_module.how": "Craft it together with a drill to install it",
        f"tooltip.{NS}.drill.area": "Area: %sx%s (sneak + right-click to change)",
        f"tooltip.{NS}.drill.collect_on": "Drops go to your inventory (right-click to turn off)",
        f"tooltip.{NS}.drill.collect_off": "Drops fall on the ground (right-click to send them to your inventory)",
        f"tooltip.{NS}.drill.module": "%s %s/%s",
        f"message.{NS}.drill.collect_on": "Drill: drops go straight to your inventory",
        f"message.{NS}.drill.collect_off": "Drill: drops fall on the ground",
    })
    with open(lang_path, "w") as f:
        json.dump(lang, f, indent=2)
        f.write("\n")
    print(f"drill: {len(BATTERIES)} batteries in the tag")


if __name__ == "__main__":
    main()
