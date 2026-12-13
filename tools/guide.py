"""Generates the Silent Crossroads guide (a Patchouli book, only loaded when Patchouli is installed), the recipe for it,
and the mod's advancements. Run after alloys.py and casts.py:  python3 tools/guide.py
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(__file__))
from alloy_defs import ALLOYS  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
NS = "silentcrossroads"
BOOK = f"{NS}:guide"
PMW, SGM = "productivemetalworks", "sgearmetalworks"


def write(path, obj):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        json.dump(obj, f, indent=2)
        f.write("\n")


def loaded(*mods):
    return [{"type": "neoforge:mod_loaded", "modid": m} for m in mods]


def text(*pages):
    return [{"type": "patchouli:text", "text": p} for p in pages]


# ---------------------------------------------------------------- the book

CATEGORIES = {
    "basics": ("Getting Started", "What Silent Crossroads adds to Silent Gear.", "minecraft:iron_ingot", 0, None),
    "alloys": ("Crossroads Alloys", "Metals made from two to four mods at once.", "minecraft:gold_ingot", 1, None),
    "gear_forge": ("The Gear Forge", "Mixing molten metals into alloys, with Productive Metalworks.",
                   "minecraft:blast_furnace", 2, "mod:productivemetalworks"),
    "addons": ("Add-on Gear", "Casts and fixes for other Silent Gear add-ons.", "minecraft:trident", 3, None),
}


def entries():
    lines = [f"$(l){a.name}$(): {a.parents[0].replace('_', ' ').title()} + {a.parents[1].replace('_', ' ').title()}"
             for a in ALLOYS]
    alloy_pages = ["$(br)".join(lines[i:i + 6]) for i in range(0, len(lines), 6)]
    return {
        "basics/overview": ("Silent Crossroads", "minecraft:iron_ingot", None, text(
            "Silent Crossroads gives Silent Gear materials for the metals, gems, mob drops and magic items of many "
            "other mods, each with traits that fit where it comes from. A material only appears when the mod its "
            "item comes from is installed.",
            "Open Silent Gear's $(l)material book$() to see every material's stats and traits, per part. Materials "
            "whose items aren't in your pack are left out of the book (and of Silent Gear Catalog), so the list "
            "only shows what you can actually make.",
            "Materials follow a stage ladder: early, mid, late and endgame. Traits on a material grow a level with "
            "each stage, and the material's stats sit on the same ladder as Silent Gear's own metals.")),
        "basics/energy": ("Energy Traits", "minecraft:redstone", None, text(
            "Some materials store Forge Energy on the gear itself. Energy traits show the stored energy in the "
            "tooltip, and can be charged in any charger that takes Forge Energy items.",
            "Many spend energy instead of durability, or spend some each hit for bonus damage. $(l)Solar Cell$() "
            "(Solar Flux photovoltaic cells) recharges in sunlight under open sky, and $(l)Pulse$() recharges a little "
            "every second.")),
        "basics/config": ("Settings and Checks", "minecraft:comparator", None, text(
            "The world's $(l)serverconfig/silentcrossroads-server.toml$() (also in the Mods list's config screen) "
            "turns any trait off, scales energy, damage bonuses, repair and rewards, and turns off teleports, area "
            "mining and the add-on weapon changes.",
            "$(l)/silentcrossroads check_casting$() (operators) asks Productive Metalworks' casting table, for every "
            "Crossroads alloy and every add-on cast, whether casting works, and lists anything that doesn't.")),
        "alloys/overview": ("Crossroads Alloys", "minecraft:gold_ingot", None, text(
            "Ninety-five alloys made from two to four mods' metals. An alloy only exists when all of its mods are "
            "installed. It sits at its strongest metal's tier, a step above it (a bigger step from three or four "
            "metals), and carries its metals' signature traits.",
            "$(l)Without Productive Metalworks:$() craft 2 of each metal and a catalyst into one ingot per metal.$(br2)"
            "$(l)With it:$() melt its metals in the Foundry, put equal amounts of each into the Gear Forge basin and press "
            "Mix, then cast the molten alloy into ingots or straight into parts.",
            *alloy_pages)),
        "gear_forge/building": ("Building the Gear Forge", "silentcrossroads:gear_forge_controller", "mod:productivemetalworks", [
            {"type": "patchouli:text", "text":
                "A 3x3 structure, two layers high. The bottom layer is all $(l)Gear Forge Bricks$(). The top layer is a "
                "ring of bricks around an empty basin, with the $(l)Gear Forge Controller$() in the middle of one side, "
                "facing out.$(br2)At least one brick of the top ring has to be a $(l)Gear Forge Link$(), touching a "
                "Foundry Drain of a formed Foundry."},
            {"type": "patchouli:multiblock", "name": "Gear Forge", "multiblock": {
                "pattern": [["BBB", "B B", "BCB"], ["BBB", "B0B", "BBB"]],
                "mapping": {"B": f"{NS}:gear_forge_bricks", "0": f"{NS}:gear_forge_bricks",
                            "C": f"{NS}:gear_forge_controller"}},
             "text": "Swap any top brick for a Gear Forge Link touching a Foundry Drain."}]),
        "gear_forge/mixing": ("Mixing Alloys", "minecraft:lava_bucket", "mod:productivemetalworks", text(
            "Open the controller. The left panel lists the Foundry metals Silent Gear can use. Click $(l)+$() to "
            "pour an ingot's worth into the basin (shift: as much as fits), $(l)-$() to pour one back.",
            "Press $(l)Mix$(). The metals become $(l)molten alloy$() and go back into the Foundry: 2 iron and 1 copper "
            "make 3 ingots of Iron-Copper Alloy. The mix is stored on the fluid, so different alloys stay apart.$(br2)"
            "A Crossroads alloy's metals (two to four), in equal amounts and nothing else, make that Crossroads alloy "
            "instead: two metal ingots for each alloy ingot.")),
        "gear_forge/casting": ("Casting Molten Alloy", "minecraft:anvil", "mod:productivemetalworks", text(
            "Tap molten alloy onto a casting table like any metal: an $(l)ingot cast$() makes an alloy ingot, a "
            "$(l)part cast$() from Silent Gear Metalworks makes that part, and a $(l)Silent Gear blueprint$() used as "
            "the cast makes that part too (blueprints are kept, templates used up).",
            "Silent Gear alloy ingots melt back into molten alloy of the same mix. Graded or starcharged ingots lose "
            "their grade and charge when melted, so grade and charge the cast part instead.")),
        "addons/casts": ("Casts for Add-on Gear", "minecraft:iron_ingot", "mod:sgearmetalworks", text(
            "With Silent Gear Metalworks, Silent Crossroads adds casts for every main part of $(l)ReverieGear$() "
            "(weapon heads and blades, limbs, barrels, spellbook covers, shield plates, armor plates and robe fabrics) "
            "and for the $(l)Silent Gear: Shuriken$() blade.",
            "Pour 360 mB of molten steel over a part on a casting table to make its cast (the part is used up). Then "
            "pour any castable metal into the cast to make that part from it, molten Crossroads alloys included. "
            "It takes as many ingots as the part's crafting recipe takes materials.")),
        "addons/reveriegear": ("ReverieGear Weapons", "minecraft:trident", "mod:reveriegear", text(
            "ReverieGear's weapons and armor are built on Silent Gear's own gear types, so every material and trait "
            "works on them.$(br2)$(l)Lunge Spear:$() hold use to charge, then release to dash forward and strike "
            "everything in front of you. A full charge goes further and hits harder.",
            "$(l)Gale Spinner:$() its whirl hits harder and every hit lands, instead of most being lost to the "
            "target's hurt cooldown.$(br2)$(l)Mode Pickaxe and Wide Excavator:$() each swing takes part of the time "
            "the extra blocks would take. Sneak to mine one block at full speed.$(br2)These are off when Reverie Gear "
            "Fixes is installed.")),
    }


def book():
    out = os.path.join(ROOT, f"assets/{NS}/patchouli_books")
    if os.path.isdir(out):
        shutil.rmtree(out)
    write(f"data/{NS}/patchouli_books/guide/book.json", {
        "name": "Silent Crossroads Guide",
        "landing_text": "Silent Gear materials for the mods in your pack, Crossroads alloys, the Gear Forge and casts "
                        "for add-on gear. Everything here only shows up when the mods it needs are installed.",
        "version": 1, "use_resource_pack": True, "show_progress": False, "i18n": False,
        "model": "patchouli:book_brown", "creative_tab": f"{NS}:main"})
    for cid, (name, desc, icon, sort, flag) in CATEGORIES.items():
        cat = {"name": name, "description": desc, "icon": icon, "sortnum": sort}
        if flag:
            cat["flag"] = flag
        write(f"assets/{NS}/patchouli_books/guide/en_us/categories/{cid}.json", cat)
    for i, (path, (name, icon, flag, pages)) in enumerate(entries().items()):
        entry = {"name": name, "icon": icon, "category": f"{NS}:{path.split('/')[0]}", "sortnum": i, "pages": pages}
        if flag:
            entry["flag"] = flag
        write(f"assets/{NS}/patchouli_books/guide/en_us/entries/{path}.json", entry)
    write(f"data/{NS}/recipe/guide.json", {
        "neoforge:conditions": loaded("patchouli"), "type": "minecraft:crafting_shapeless", "category": "misc",
        "ingredients": [{"item": "minecraft:book"}, {"tag": "c:ingots/iron"}],
        "result": {"id": "patchouli:guide_book", "count": 1, "components": {"patchouli:book": BOOK}}})


# ---------------------------------------------------------------- advancements

def advancement(aid, parent, icon, title, desc, criteria, frame="task", conditions=None, hidden=False):
    adv = {"display": {"icon": {"id": icon}, "title": title, "description": desc, "frame": frame,
                       "show_toast": True, "announce_to_chat": True, "hidden": hidden},
           "criteria": criteria, "requirements": [list(criteria)]}
    if parent:
        adv["parent"] = f"{NS}:{parent}"
    else:
        adv["display"]["background"] = "minecraft:textures/block/smooth_basalt.png"
        adv["display"]["show_toast"] = False
        adv["display"]["announce_to_chat"] = False
    if conditions:
        adv["neoforge:conditions"] = conditions
    write(f"data/{NS}/advancement/{aid}.json", adv)


def has(items):
    return {"trigger": "minecraft:inventory_changed", "conditions": {"items": [{"items": items}]}}


def advancements():
    out = os.path.join(ROOT, f"data/{NS}/advancement")
    if os.path.isdir(out):
        shutil.rmtree(out)
    write(f"data/{NS}/tags/item/alloy_ingots.json", {"replace": False, "values": [
        {"id": f"{NS}:{a.id}_ingot", "required": False} for a in ALLOYS]})
    advancement("root", None, "minecraft:iron_ingot", "Silent Crossroads",
                "Silent Gear materials from the mods in your pack", {"tick": {"trigger": "minecraft:tick"}})
    advancement("first_alloy", "root", "minecraft:gold_ingot", "Where Two Roads Meet",
                "Get a Crossroads alloy ingot, made from several mods' metals", {"alloy": has(f"#{NS}:alloy_ingots")})
    advancement("gear_forge", "root", f"{NS}:gear_forge_controller", "Forged Together",
                "Get a Gear Forge Controller, to mix molten metals into alloys",
                {"controller": has(f"{NS}:gear_forge_controller")}, conditions=loaded(PMW))
    advancement("first_cast", "gear_forge", f"{PMW}:ingot_cast", "Made to Measure",
                "Get a cast for an add-on weapon or armor part", {"cast": has(f"#{NS}:casts")},
                conditions=loaded(PMW, SGM))


def main():
    book()
    advancements()
    print(len(entries()), "guide entries, 4 advancements")


if __name__ == "__main__":
    main()
