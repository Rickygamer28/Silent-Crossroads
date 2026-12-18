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
    "drill": ("The Drill", "A battery-powered Silent Gear drill, its parts, batteries and modules.",
              f"{NS}:drill_head", 4, None),
}

MODULES = [("speed", "Speed", "+25% mining speed a level (up to 3)."),
           ("efficiency", "Efficiency", "20% less energy a block a level (up to 3)."),
           ("capacity", "Capacity", "Holds 50% more than its battery a level (up to 3)."),
           ("area", "Area", "Unlocks 5x5 area mining."),
           ("silk_touch", "Silk Touch", "Blocks drop themselves. Not together with Fortune."),
           ("fortune", "Fortune", "Fortune I, II, III on everything it mines (up to 3). Not with Silk Touch."),
           ("auto_smelt", "Auto-smelt", "Ores and raw ores come out smelted."),
           ("void", "Void", "Deletes cobblestone, dirt, netherrack and other junk stone."),
           ("torch", "Torch", "Places a torch from your inventory where it's dark underground.")]


def drill_entries():
    # one module a page: a crafting page has room for one recipe and a line or two under it
    module_pages = [{"type": "patchouli:crafting", "recipe": f"{NS}:drill/drill_module_{mid}",
                     "text": f"$(l){name}:$() {desc}"} for mid, name, desc in MODULES]
    return {
        "drill/overview": ("The Drill", f"{NS}:drill_head", None, text(
            "A Silent Gear drill that runs on a battery. Compared with a pickaxe of the same head it mines "
            "$(l)1.5x faster$() (more with Speed modules), digs everything a pickaxe $(l)and$() a shovel can, and "
            "spends energy instead of durability while it has charge. With an empty battery the motor stalls: it "
            "mines as slowly as your hand until you charge it.",
            "$(l)Sneak + right-click:$() switch between 1x1, 3x3 and (with the Area module) 5x5. Wider areas mine "
            "a little slower per swing but break many blocks at once; it skips blocks much harder than the one you "
            "aim at.$(br2)$(l)Right-click:$() send drops straight to your inventory, or let them fall.",
            "Energy per block is the block's hardness: Efficiency (the enchantment and the module) lowers it. Any "
            "Forge Energy charger refills the drill.$(br2)Silent Gear's tips, coatings, grips, bindings and upgrades "
            "work on it and show on the model: a tip colours the front of the bit, a coating the rest, and the Wide "
            "Plate makes the bit bigger.")),
        "drill/crafting": ("Building a Drill", f"{NS}:drill_blueprint", None, [
            {"type": "patchouli:text", "text":
                "Shapeless: a $(l)Drill Head$(), a $(l)Drill Body$() and $(l)a battery$().$(br2)$(l)Drill Head:$() the "
                "Drill Blueprint and 4 main materials (or 360 mB in a Drill Head Cast). It sets the mining tier, "
                "speed and durability.$(br2)$(l)Drill Body:$() the Drill Body Blueprint and 2 rod materials, blaze "
                "rods included (or 180 mB of a metal in a Drill Body Cast). It sets the housing's colour and the rod's "
                "stats."},
            {"type": "patchouli:crafting", "recipe": f"{NS}:drill/drill_blueprint",
             "recipe2": f"{NS}:drill/drill_body_blueprint"},
            {"type": "patchouli:text", "text":
                "Blueprints are kept when you craft; templates (template boards instead of paper) are used up.$(br2)"
                "Then craft the head, the body and a battery together, in any order, to get the drill."}]),
        "drill/batteries": ("Batteries", "minecraft:redstone_block", None, text(
            "Any battery item or block of a supported mod: Powah batteries and energy cells, Mekanism energy "
            "tablets and cubes, Draconic Evolution capacitors, Actually Additions batteries, Ender IO capacitor "
            "banks, Oritech batteries, Immersive Engineering capacitors, Flux Networks storages and Allthemodium "
            "capacitors (item tag silentcrossroads:drill_batteries).",
            "The drill holds what its battery holds and keeps its charge. Each battery's tooltip says how much "
            "that is. A Draconic capacitor holds nothing until you install Energy modules in it.$(br2)Craft the "
            "drill with another battery to swap it: the old one comes back with the drill's charge in it. Craft "
            "the drill on its own to take the battery out.")),
        "drill/modules": ("Upgrade Modules", f"{NS}:drill_module_speed", None, [
            {"type": "patchouli:text", "text":
                "Craft a module together with the drill to install it, one level per craft. A module is iron round a "
                "$(l)tech component$() of a supported mod: a Mekanism circuit, Powah capacitor, Ender IO capacitor, "
                "AE2 processor, Refined Storage processor, Draconic core and others (a block of redstone works too). "
                "Area, Silk Touch and Fortune take an advanced one (or a block of diamond)."},
            *module_pages]),
        "drill/readout": ("The Readout", "minecraft:clock", None, text(
            "While you hold a drill, a small readout beside the hotbar shows its area mode, where drops go, the "
            "Silk Touch, Fortune, Auto-smelt and Void modules it has, and an energy bar with its charge (red when "
            "there's no battery).$(br2)Turn it off with $(l)drill_hud$() in the config.")),
    }


LANG = {}


def name_of(material):
    if not LANG:
        LANG.update(json.load(open(os.path.join(ROOT, f"assets/{NS}/lang/en_us.json"))))
    return LANG.get(f"material.{NS}.{material}", material.replace("_", " ").title())


def listed(names):
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def mod_flag(mods):
    return f"mod:{mods[0]}" if len(mods) == 1 else "&" + ",".join(f"mod:{m}" for m in mods)


TIER_NAMES = ["Wood", "Stone", "Iron", "Diamond", "Netherite", "Endgame"]


def alloy_entries():
    """One page per Crossroads alloy, locked until you've held all of its metals (its discovery advancement)."""
    import bonuses
    out = {}
    for a in ALLOYS:
        main = json.load(open(os.path.join(ROOT, f"data/{NS}/silentgear_materials/{a.id}.json")))["properties"][
            "silentgear:main"]
        v = {k: (main[k]["value"] if isinstance(main.get(k), dict) else main.get(k)) for k in
             ("durability", "attack_damage", "harvest_speed", "armor", "armor_toughness")}
        catalyst = a.catalyst.split(":")[1].replace("_", " ").title()
        metals = [name_of(p) for p in a.parents]
        halves, _ = bonuses.set_for(a)
        set_lines = "$(br)".join(
            f"$(l){bonuses.HALVES[h][0]} {bonuses.ROMAN[lvl]}:$() {bonuses.HALVES[h][1](lvl)[1]}." for h, lvl in halves)
        out[f"alloys/{a.id}"] = (a.name, f"{NS}:{a.id}_ingot", mod_flag(a.mods), [
            {"type": "patchouli:spotlight", "item": f"{NS}:{a.id}_ingot", "text":
                f"Made from {listed(metals)}, with {catalyst} in the crafting grid (or mixed in equal parts in the "
                f"Gear Forge).$(br2){TIER_NAMES[min(5, int(main['harvest_tier']['level_hint']))]} tier: "
                f"{round(v['durability'])} durability, {v['attack_damage']:g} attack, "
                f"{v['harvest_speed']:g} mining speed, {round(v['armor'] or 0)} armor."},
            {"type": f"{NS}:gear_preview", "material": f"{NS}:{a.id}", "text":
                f"{a.name} gear as it looks in your game: with $(l)gear shading$() its metals ({listed(metals)}) flow "
                f"along every part. Hover over a piece to see its name."},
            {"type": "patchouli:text", "title": "Set Bonus", "text":
                f"A full set of armor with {a.name} plates gives:$(br2){set_lines}$(br2)Nine ingots make a "
                f"$(l)Block of {a.name}$(). With Productive Metalworks, the block melts in the Foundry and molten {a.name} "
                f"casts back into it in a casting basin."}],
            f"{NS}:alloys/{a.id}")
    return out


def entries():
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
            "Crossroads alloy and every add-on cast, whether casting works, and lists anything that doesn't.",
            "$(l)/silentcrossroads gear <type>$() (operators) gives Silent Gear gear with random materials it can be "
            "made from: $(l)random$() or $(l)armor_set$() for the type, then $(l)material <id>$() for the head, or "
            "$(l)mixed$() for a head of three materials with a tip, grip and binding, then a count and players.",
            "Each player's own $(l)config/silentcrossroads-client.toml$() sets gear shading: on or off, its strength, "
            "and on or off for held items, worn armor, arrows and the trident, and item models; and vanilla shapes.")),
        "basics/gear_shading": ("Gear Shading", "minecraft:iron_sword", None, [
            {"type": "patchouli:text", "text":
                "Silent Gear tints each part of a tool with one flat colour, so an alloy, a head made from several "
                "materials or a rainbow material all come out one colour. With Silent Crossroads every part is "
                "$(l)shaded$() instead, in the colours of the item it was made from: shadows and highlights in the "
                "material's own hues, every colour of a multi-colour item, and animated items animate."},
            {"type": "patchouli:text", "text":
                "It covers tools, bows, armor icons, curios, part items, worn armor and elytra, shields, arrows in "
                "flight, the trident and the drill. Swords, pickaxes, axes, shovels and hoes take $(l)vanilla's "
                "shapes$(); the other tools get stick-style handles.$(br2)Each player can tune it in the client "
                "settings (the Mods list's config screen): the shading strength, and each part of it on or off."},
            {"type": f"{NS}:gear_preview", "material": "silentgear:iron", "text": "Iron."},
            {"type": f"{NS}:gear_preview", "material": "silentgear:gold", "text": "Gold: amber shadows, bright highlights."},
            {"type": f"{NS}:gear_preview", "material": "silentgear:diamond", "text": "Diamond."},
            {"type": f"{NS}:gear_preview", "material": "silentgear:crimson_steel", "text": "Crimson Steel."},
            {"type": f"{NS}:gear_preview", "material": f"{NS}:infinity", "flag": "mod:avaritia",
             "text": "Infinity: its ingot's animated rainbow runs over the gear."}]),
        "basics/spirits": ("Spirits and Primal Crystals", "minecraft:amethyst_shard", "|mod:malum,mod:thaumaturge", text(
            "Malum's nine $(l)spirits$() and Thaumaturge's seven $(l)primal vis crystals$() (Aer, Aqua, Ignis, Ordo, "
            "Perditio, Terra, Vitium) are Silent Gear materials. Each brings one trait of its own: Sacred heals and "
            "smites undead, Aerial and Aer make you lighter on your feet, Infernal and Ignis burn, and so on.",
            "Silent Gear only puts $(l)settings$() on rings, bracelets and necklaces, so on jewelry they are the gem "
            "setting. On tools and armor they go on as a $(l)coating$().",
            "A full set of armor with all four $(l)coatings$() made from the same spirit or crystal gets a "
            "$(l)coating set$() bonus on top, whatever the plates are made of. Each coated piece's tooltip shows it "
            "and how many pieces you're wearing.")),
        "alloys/overview": ("Crossroads Alloys", "minecraft:gold_ingot", None, text(
            "Ninety-eight alloys made from two to four mods' metals. An alloy only exists when all of its mods are "
            "installed. It sits at its strongest metal's tier, a step above it (a bigger step from three or four "
            "metals), and carries its metals' signature traits.",
            "$(l)Without Productive Metalworks:$() craft 2 of each metal and a catalyst into one ingot per metal.$(br2)"
            "$(l)With it:$() melt its metals in the Foundry, put equal amounts of each into the Gear Forge basin and press "
            "Mix, then cast the molten alloy into ingots or straight into parts.",
            "Each alloy gets its own page here once you've $(l)held all of its metals$(): the page shows what it's "
            "made of, its stats and its set bonus. A Crossroads Alloys advancement tab keeps track of the ones "
            "you've found.$(br2)A full set of armor made from one alloy gets a $(l)set bonus$(), put together from "
            "halves its metals bring. Its armor's tooltip shows the set bonus.")),
        **alloy_entries(),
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
        "gear_forge/recycling": ("Melting and Repairing Gear", "minecraft:anvil", "mod:productivemetalworks", text(
            "$(l)Melting:$() drop old Silent Gear tools, weapons or armor into the Foundry. The metal of their main "
            "part (head, blade or plates) comes back as fluid: three quarters of what went in, less the more worn "
            "they are, in whole nuggets. Rods, tips, coatings and materials that don't melt are lost. A drill with a "
            "battery in it doesn't melt, so take the battery out first.",
            "$(l)Repairing:$() put damaged gear on a casting table as the cast and pour the molten metal its main part "
            "is made of over it (molten alloy of the right mix for alloys). It comes out fully repaired, for the share "
            "of that metal its wear stands for: a head of three iron ingots at half durability takes 140 mB. Gear whose "
            "head mixes materials uses Silent Gear's own repair instead.")),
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
        **drill_entries(),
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
    for i, (path, (name, icon, flag, pages, *lock)) in enumerate(entries().items()):
        entry = {"name": name, "icon": icon, "category": f"{NS}:{path.split('/')[0]}", "sortnum": i, "pages": pages}
        if flag:
            entry["flag"] = flag
        if lock:
            entry["advancement"] = lock[0]
        write(f"assets/{NS}/patchouli_books/guide/en_us/entries/{path}.json", entry)
    # the gear preview page: a row of real gear made from one material, drawn by the game (client/GuideGearPreview)
    write(f"assets/{NS}/patchouli_books/guide/en_us/templates/gear_preview.json", {"components": [
        {"type": "patchouli:custom", "class": f"io.github.rickygamer28.{NS}.client.GuideGearPreview",
         "material": "#material", "gear": "#gear", "x": 0, "y": 6},
        {"type": "patchouli:text", "text": "#text", "x": 0, "y": 42}]})
    write(f"data/{NS}/recipe/guide.json", {
        "neoforge:conditions": loaded("patchouli"), "type": "minecraft:crafting_shapeless", "category": "misc",
        "ingredients": [{"item": "minecraft:book"}, {"tag": "c:ingots/iron"}],
        "result": {"id": "patchouli:guide_book", "count": 1, "components": {"patchouli:book": BOOK}}})


# ---------------------------------------------------------------- advancements

def advancement(aid, parent, icon, title, desc, criteria, frame="task", conditions=None, hidden=False, all_of=False,
                announce=True):
    adv = {"display": {"icon": {"id": icon}, "title": title, "description": desc, "frame": frame,
                       "show_toast": True, "announce_to_chat": announce, "hidden": hidden},
           "criteria": criteria,
           # all_of: every criterion is needed (each its own requirement); otherwise any one of them
           "requirements": [[c] for c in criteria] if all_of else [list(criteria)]}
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
    advancement("first_drill", "root", f"{NS}:drill_head", "Bit by Bit",
                "Build a battery-powered drill", {"drill": has(f"{NS}:drill")})
    # Crossroads Alloys tab: an alloy is discovered once you've held all of its metals; that unlocks its guide page.
    # Hidden until done, so the tab fills in as you find them.
    advancement("alloys/root", None, "minecraft:gold_ingot", "Crossroads Alloys",
                "Hold all the metals of an alloy to discover it", {"tick": {"trigger": "minecraft:tick"}})
    for a in ALLOYS:
        metals = {}
        for p in a.parents:
            from alloy_defs import material_file
            ing = json.load(open(material_file(p, ROOT)))["crafting"]["ingredient"]
            metals[p] = has("#" + ing["tag"] if "tag" in ing else ing["item"])
        advancement(f"alloys/{a.id}", "alloys/root", f"{NS}:{a.id}_ingot", f"Discovered: {a.name}",
                    f"Held {listed([name_of(p) for p in a.parents])}", metals, conditions=loaded(*a.mods),
                    hidden=True, all_of=True, announce=False)


def main():
    book()
    advancements()
    print(len(entries()), f"guide entries, {5 + 1 + len(ALLOYS)} advancements")


if __name__ == "__main__":
    main()
