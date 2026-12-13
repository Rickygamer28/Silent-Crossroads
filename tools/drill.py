"""Data for the drill (DrillSetup.java): its recipes, models, tags and names.

- the drill head: a blueprint (or template) and four main materials, like Silent Gear's other heads; Silent Gear
  Metalworks casts it too (tools/casts.py adds the Drill Head Cast) and the Gear Forge makes it from a blueprint
- the drill: a drill head and a rod (the rod is its body and grip), or the quick recipe with the blueprint
- the battery: a drill plus any item in silentcrossroads:drill_batteries (Forge Energy items and blocks of the mods
  Silent Crossroads supports); a drill alone gives its battery back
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


def material():
    return {"type": f"{SG}:material", "gear_type": f"{NS}:drill", "part_type": f"{SG}:main"}


def blueprint():
    return {"type": f"{SG}:blueprint", "gear_type": f"{NS}:drill", "part_type": f"{SG}:main"}


def main():
    r = f"data/{NS}/recipe/drill"
    write(f"{r}/drill_head.json", {"type": f"{SG}:compound_part", "category": "equipment",
                                   "ingredients": [blueprint()] + [material()] * HEAD_MATERIALS,
                                   "result": {"count": 1, "id": f"{NS}:drill_head"}})
    write(f"{r}/drill.json", {"type": f"{SG}:gear_crafting", "category": "equipment",
                              "ingredients": [{"item": f"{NS}:drill_head"},
                                              {"type": f"{SG}:part_type", "part_type": f"{SG}:rod"}],
                              "result": {"count": 1, "id": f"{NS}:drill"}})
    write(f"{r}/drill_quick.json", {"type": f"{SG}:gear_crafting", "category": "equipment",
                                    "ingredients": [blueprint()] + [material()] * HEAD_MATERIALS
                                                   + [{"type": f"{SG}:part_type", "part_type": f"{SG}:rod"}],
                                    "result": {"count": 1, "id": f"{NS}:drill"}})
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

    # what it mines, what it is, what can power it
    write(f"data/{NS}/tags/block/mineable/drill.json",
          {"replace": False, "values": ["#minecraft:mineable/pickaxe", "#minecraft:mineable/shovel"]})
    write(f"data/{NS}/tags/item/drill_batteries.json",
          {"replace": False, "values": [{"id": b, "required": False} for b in BATTERIES]})
    for tag in ("minecraft:pickaxes", "minecraft:shovels", "minecraft:enchantable/mining",
                "minecraft:enchantable/mining_loot", "minecraft:enchantable/durability", "c:tools/mining_tool"):
        ns, path = tag.split(":")
        write(f"data/{ns}/tags/item/{path}.json", {"replace": False, "values": [f"{NS}:drill"]})

    # models: rod (body and grip), head (bit) and the shading, tinted like Silent Gear's tools (0 rod, 1 main)
    m = f"assets/{NS}/models/item"
    write(f"{m}/drill.json", {"parent": "minecraft:item/handheld",
                              "textures": {"layer0": f"{NS}:item/drill/rod", "layer1": f"{NS}:item/drill/main",
                                           "layer2": f"{NS}:item/drill/_highlight"}})
    write(f"{m}/drill_head.json", {"parent": "minecraft:item/generated",
                                   "textures": {"layer0": f"{NS}:item/drill/main", "layer1": f"{NS}:item/drill/_highlight",
                                                "layer2": f"{SG}:item/part_marker"}})
    for kind in ("blueprint", "template"):
        write(f"{m}/drill_{kind}.json", {"parent": "minecraft:item/generated",
                                         "textures": {"layer0": f"{SG}:item/{kind}", "layer1": f"{NS}:item/blueprint_drill"}})

    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    lang.update({
        f"item.{NS}.drill": "Drill",
        f"item.{NS}.drill_head": "Drill Head",
        f"item.{NS}.drill_blueprint": "Drill Blueprint",
        f"item.{NS}.drill_template": "Drill Template",
        f"gearType.{NS}.drill": "Drill",
        f"tooltip.{NS}.drill.battery": "Battery: %s",
        f"tooltip.{NS}.drill.no_battery": "No battery: craft it with a battery (Mekanism, Draconic Evolution, Powah...)",
    })
    with open(lang_path, "w") as f:
        json.dump(lang, f, indent=2)
        f.write("\n")
    print(f"drill: {len(BATTERIES)} batteries in the tag")


if __name__ == "__main__":
    main()
