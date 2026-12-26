"""Generates the Silent Crossroads guide (a Patchouli book, only loaded when Patchouli is installed), the recipe for it,
and the mod's advancements. Run after alloys.py and casts.py:  python3 tools/guide.py
"""
import json
import re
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
    # id: (name, description, icon, sort, flag, parent)
    "basics": ("Getting Started", "What Silent Crossroads adds to Silent Gear, and how to read this book.",
               "minecraft:iron_ingot", 0, None, None),
    "materials": ("Materials by Mod", "Every Silent Gear material Silent Crossroads adds, mod by mod: what it's made "
                  "from, what parts it makes and its traits.", "minecraft:diamond", 1, None, None),
    "alloys": ("Crossroads Alloys", "Metals made from two to four mods at once.", "minecraft:gold_ingot", 2, None, None),
    "bonuses": ("Set Bonuses", "Full alloy armor sets, coating sets and trait combos: the bonuses that come from "
                "putting the right pieces together.", "minecraft:netherite_chestplate", 3, None, None),
    "foundry": ("The Foundry", "Melting and casting metals with Productive Metalworks: heat, fuel, amounts, and what "
                "to check when something won't melt.", "productivemetalworks:casting_table", 4,
                "mod:productivemetalworks", None),
    "gear_forge": ("The Gear Forge", "Mixing molten metals into alloys, with Productive Metalworks.",
                   "minecraft:blast_furnace", 5, "mod:productivemetalworks", None),
    "addons": ("Add-on Gear", "Casts, shading and fixes for other Silent Gear add-ons.", "minecraft:trident", 6,
               None, None),
    "drill": ("The Drill", "A battery-powered Silent Gear drill, its parts, batteries and modules.",
              f"{NS}:drill_head", 7, None, None),
    "part_finder": ("Part Finder", "Looking for a trait? Which materials give it on each part: grips, bindings, "
                    "bowstrings, linings, tips and the rest.", "minecraft:spyglass", 8, None, None),
}
# Materials by Mod is split like the docs (tools/mod_names.py)
MATERIAL_SECTIONS = {
    "Magic mods": ("materials_magic", "minecraft:enchanted_book", "Spirits, vis, mana, souls and spellbooks."),
    "Tech mods": ("materials_tech", "minecraft:redstone", "Machines, energy, matter and automation."),
    "Adventure and boss mods": ("materials_adventure", "minecraft:wither_skeleton_skull",
                                "Dimensions, dragons and boss drops."),
    "Ore mods": ("materials_ores", "minecraft:raw_iron", "New ores and their metals."),
    "Creatures, nature and vanilla": ("materials_nature", "minecraft:turtle_scute",
                                      "Mob drops, the sea, plants and vanilla items."),
}
for _i, (_name, (_cid, _icon, _desc)) in enumerate(MATERIAL_SECTIONS.items()):
    CATEGORIES[_cid] = (_name, _desc, _icon, _i, None, "materials")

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
            "Any battery of a supported mod:$(li)Powah batteries and cells$(li)Mekanism tablets and cubes"
            "$(li)Draconic capacitors$(li)Actually Additions batteries$(li)Ender IO capacitor banks$(li)Oritech "
            "batteries$(li)Immersive Engineering capacitors$(li)Flux Networks storages$(li)Allthemodium capacitors"
            "$(br2)Packs can add more with the tag silentcrossroads:drill_batteries.",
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


def alloy_difficulty_line(aid):
    """"Difficulty: 4.5 of 5 (endgame)." from tools/difficulty_info.py."""
    import difficulty_info
    x = difficulty_info.info(aid)
    if not x:
        return ""
    return f"$(br2)$(l)Difficulty:$() {x['d']:g} of 5 ({difficulty_info.BANDS[difficulty_info.band(x['d']) - 1][1]})."


def alloy_entries():
    """One page per Crossroads alloy, locked until you've held all of its metals (its discovery advancement)."""
    import bonuses
    out = {}
    temps = melting_temperatures()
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
        # shown when the alloy is in the game: its mods installed and not left out by the startup config
        # (compat/PatchouliFlags.java sets the flag)
        out[f"alloys/{a.id}"] = (a.name, f"{NS}:{a.id}_ingot", f"{NS}_alloy_{a.id}", [
            {"type": "patchouli:spotlight", "item": f"{NS}:{a.id}_ingot", "text":
                f"Made from {listed(metals)}, plus {catalyst} in the crafting grid, or mixed in the Gear Forge."
                f"$(br2){TIER_NAMES[min(5, int(main['harvest_tier']['level_hint']))]} tier: "
                f"{round(v['durability'])} durability, {v['attack_damage']:g} attack, "
                f"{v['harvest_speed']:g} speed, {round(v['armor'] or 0)} armor."},
            {"type": f"{NS}:gear_preview", "material": f"{NS}:{a.id}", "text":
                f"{a.name} gear, shaded in its metals' colours. Hover over a piece to see its name."
                + alloy_difficulty_line(a.id)
                + (f"$(br2)Melts at $(hot)$(l){temps[a.id]}$() in the Foundry"
                   f"{', with soul lava or high-powered coils' if temps[a.id] > 1500 else ''}." if a.id in temps else "")},
            {"type": "patchouli:text", "title": "Set Bonus", "text":
                f"A full set of {a.name} armor gives:$(br2){set_lines}"
                f"$(br2)Nine ingots make a block, which melts and casts like the ingots."}],
            f"{NS}:alloys/{a.id}")
    return out


# ---------------------------------------------------------------- shared helpers for the new sections

STAGES = {"basic": "early game", "intermediate": "mid game", "advanced": "late game", "endgame": "endgame"}
PARTS = {"main": "Head", "rod": "Handle", "tip": "Tip", "coating": "Coating", "grip": "Grip", "binding": "Binding",
         "lining": "Lining", "setting": "Setting", "cord": "Bowstring", "fletching": "Fletching",
         "adornment": "Adornment"}
KINDS = {"metal": "Metal", "gem": "Gem", "organic": "Mob drop", "cloth": "Cloth", "fiber": "Fiber", "wood": "Wood",
         "rock": "Stone", "slime": "Slime", "dust": "Dust", "crystal": "Crystal"}
SG_TRAITS = {}


def trait_name(tid):
    ns, path = tid.split(":", 1) if ":" in tid else ("silentgear", tid)
    if ns == "silentgear":
        if not SG_TRAITS:
            SG_TRAITS.update(json.load(open(os.path.join(os.path.dirname(__file__), "silentgear_trait_names.json"))))
        return SG_TRAITS.get(path, path.replace("_", " ").title())
    name_of("x")
    return LANG.get(f"trait.{ns}.{path}", path.replace("_", " ").title())


ROMAN_LV = ["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]


def material_json(mid):
    return json.load(open(os.path.join(ROOT, f"data/{NS}/silentgear_materials/{mid}.json")))


def material_card(mid):
    """The short text under a material's item: what it is, the parts it makes, its head stats and its traits."""
    d = material_json(mid)
    cats = d["crafting"]["categories"]
    kind = next((KINDS[c] for c in cats if c in KINDS), "Material")
    stage = next((STAGES[c] for c in cats if c in STAGES), None)
    props = {k.split(":", 1)[1]: v for k, v in d["properties"].items()}
    parts = [PARTS[p] for p in PARTS if p in props]
    lines = [f"{kind}{', ' + stage if stage else ''}.", "$(metal)$(l)Parts:$() " + ", ".join(parts) + "."]
    main = props.get("main")
    if main and "durability" in main:
        tier = main.get("harvest_tier", {}).get("name", "")
        dur = main["durability"]["value"] if isinstance(main["durability"], dict) else main["durability"]
        lines.append(f"$(metal)$(l)Head:$() {tier.replace('_', ' ').title() + ' tier, ' if tier else ''}{round(dur)} durability.")
    # up to two groups of traits, each naming every part that carries exactly those traits (a grip and a binding of
    # the same cloth often share theirs), and no trait shown twice
    groups, seen = [], set()
    for part in ("main", "coating", "rod", "tip", "grip", "binding", "lining", "setting", "cord", "fletching"):
        full = props.get(part, {}).get("traits", [])
        key = sorted((t["trait"], t.get("level", 1)) for t in full)
        same = next((g for g in groups if key and g["key"] == key), None)
        if same:
            same["parts"].append(part)
            continue
        traits = [t for t in full if t["trait"] not in seen][:3]
        seen |= {t["trait"] for t in full}
        if traits and len(groups) < 2:
            groups.append({"key": key, "traits": traits, "parts": [part]})
    shown = [f"{', '.join(trait_name(t['trait']) + ' ' + ROMAN_LV[min(10, t.get('level', 1))] for t in g['traits'])} "
             f"({', '.join(PARTS[p].lower() for p in g['parts'])})" for g in groups]
    if shown:
        lines.append("$(metal)$(l)Traits:$() " + "; ".join(shown) + ".")
    import difficulty_info
    name_of("x")
    how = difficulty_info.english(mid, LANG)
    if how:
        lines.append(f"$(metal)$(l)Difficulty:$() {how}")
    ms = METAL_SETS.get(mid)
    if ms:
        import bonuses
        lines.append(f"$(metal)$(l)Full set:$() {bonuses.HALVES[ms['half']][0]} {bonuses.ROMAN[ms['level']]}.")
    return "$(br)".join(lines)


METAL_SETS = {x["id"]: x for x in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "metal_sets.json")))} \
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "metal_sets.json")) else {}


def melting_temperatures():
    """material or alloy id -> the temperature its ingot or gem melts at, from our melting recipes."""
    out = {}
    for f in sorted(os.listdir(os.path.join(ROOT, f"data/{NS}/recipe/melting"))):
        for form in ("_ingot.json", "_gem.json", "_metal.json"):
            if f.endswith(form):
                d = json.load(open(os.path.join(ROOT, f"data/{NS}/recipe/melting", f)))
                out.setdefault(f[: -len(form)], d.get("minimum_temperature", 0))
    return out


def paged(title, lines, per_page=None, intro=None):
    """A list as one text page; fit_pages splits it over as many pages as it needs."""
    page = {"type": "patchouli:text", "text": (intro + "$(br)" if intro else "") + "".join(f"$(li){l}" for l in lines)}
    if title:
        page["title"] = title
    return [page]


GUIDE_TAGS = set()


def tag_flag(tag):
    """The config flag compat/PatchouliFlags.java sets when an item tag has items."""
    return "silentcrossroads_tag_" + tag.replace(":", "_").replace("/", "_")


# ---------------------------------------------------------------- Materials by Mod

def material_entries():
    sys.path.insert(0, os.path.dirname(__file__))
    from mod_names import MOD_NAMES, SECTIONS
    index = json.load(open(os.path.join(os.path.dirname(__file__), "material_index.json")))
    by_mod = {}
    for mid, info in index.items():
        if os.path.exists(os.path.join(ROOT, f"data/{NS}/silentgear_materials/{mid}.json")):
            by_mod.setdefault(info["mod"], []).append(mid)
    section_of = {m: sec for sec, mods in SECTIONS.items() for m in mods}
    out = {}
    for mod in sorted(by_mod, key=lambda m: MOD_NAMES.get(m, m).lower()):
        mids = sorted(by_mod[mod], key=lambda m: name_of(m).lower())
        cat = MATERIAL_SECTIONS[section_of.get(mod, "Creatures, nature and vanilla")][0]
        mod_name = MOD_NAMES.get(mod, mod)
        names = [name_of(m) for m in mids]
        intro = (f"Silent Gear materials from {mod_name}"
                 + (f": {listed(names)}." if len(mids) <= 5 else ", one per page.")
                 + "$(br2)Each page shows the item, the parts it makes, its head stats and its main traits. Silent "
                   "Gear's own book has every stat.")
        pages = [{"type": "patchouli:text", "text": intro}]
        icon = next((index[m]["item"] for m in mids if safe_icon(index[m]["item"], "") != ""), index[mids[0]]["item"])
        for mid in mids:
            # the material's own tag, not one item: an item missing from the game would stop the whole book
            # loading, and the page only shows when the tag has items (compat/PatchouliFlags.java)
            tag = material_json(mid)["crafting"]["ingredient"]["tag"]
            GUIDE_TAGS.add(tag)
            pages.append({"type": "patchouli:spotlight", "item": f"tag:{tag}", "title": name_of(mid),
                          "text": material_card(mid), "flag": tag_flag(tag)})
        flag = None if mod == "minecraft" else f"mod:{mod}"
        out[f"{cat}/{mod}"] = (mod_name, icon, flag, pages)
    return out


# ---------------------------------------------------------------- Part Finder

FINDER_PARTS = [  # part, icon, what the part is for, the most names a trait lists before "and N more"
    ("binding", "minecraft:string", "Bindings tie a tool's head to its handle.", 0),
    ("grip", "minecraft:leather", "Grips wrap a tool's handle.", 0),
    ("cord", "minecraft:bow", "Bowstrings go on bows and crossbows.", 0),
    ("fletching", "minecraft:feather", "Fletchings go on arrows; their traits work on the arrow when it hits.", 0),
    ("lining", "minecraft:leather_chestplate", "Linings go inside armor.", 0),
    ("tip", "minecraft:diamond", "Tips go on the end of a tool's head.", 5),
    ("rod", "minecraft:stick", "Handles (rods) hold a tool together.", 5),
    ("coating", "minecraft:amethyst_shard", "Coatings cover a tool's or armor piece's head.", 5),
    ("setting", "minecraft:emerald", "Settings are the gem set into a ring or bracelet (Silent Gear's curios).", 5),
]


def part_finder_entries():
    """Which Crossroads materials give each trait, part by part: the reverse of Silent Gear's material book."""
    diff = json.load(open(os.path.join(ROOT, f"assets/{NS}/material_difficulty.json")))
    by_part = {}
    for f in sorted(os.listdir(os.path.join(ROOT, f"data/{NS}/silentgear_materials"))):
        mid = f[:-5]
        for key, prop in material_json(mid).get("properties", {}).items():
            part = key.split(":", 1)[-1]
            for t in prop.get("traits", []):
                by_part.setdefault(part, {}).setdefault(t["trait"], {})[mid] = t.get("level", 1)
    out = {"part_finder/overview": ("Using the Part Finder", "minecraft:spyglass", None, text(
        "Silent Gear's material book goes material by material. The Part Finder goes the other way: pick a part, "
        "find the trait you want, and see which materials give it on that part.",
        "Materials are listed easiest to get first (their difficulty, as on their pages under Materials by Mod). A "
        "level after a name (II, III) means that material gives the trait stronger; no number means level I.$(br2)"
        "The lists cover every Silent Crossroads material, so a few may come from mods your pack doesn't have. "
        "Silent Gear's own book only shows the ones you can make."))}
    for part, icon, what, cap in FINDER_PARTS:
        traits = by_part.get(part, {})
        if not traits:
            continue
        lines = []
        for tid in sorted(traits, key=lambda t: trait_name(t).lower()):
            mats = sorted(traits[tid].items(), key=lambda x: (diff.get(x[0], {}).get("d", 9), name_of(x[0]).lower()))
            names = [name_of(m) + (f" {ROMAN_LV[lv]}" if lv > 1 else "") for m, lv in mats]
            more = len(names) - cap if cap and len(names) > cap else 0
            shown = names[:cap] if more else names
            lines.append(f"$(l){trait_name(tid)}:$() " + ", ".join(shown) + (f" and {more} more" if more else ""))
        n = len({m for v in traits.values() for m in v})
        intro = (f"{what} {n} Silent Crossroads materials make {PARTS[part].lower()}s, with {len(traits)} traits "
                 "between them." + (" Each trait lists its easiest materials first." if cap else ""))
        # a long list goes in a few entries by the traits' first letters (Tips A-D, Tips E-K...), so a trait is a
        # couple of page turns away rather than forty
        letters = {}
        for line in lines:
            letters.setdefault(re.sub(r"^\$\(l\)", "", line)[0].upper(), []).append(line)
        groups, cur = [], []
        for letter in sorted(letters):
            trial = cur + [letter]
            if cur and len(fit_pages(paged(None, [l for x in trial for l in letters[x]], intro=intro))) > 12:
                groups.append(cur)
                trial = [letter]
            cur = trial
        if groups and len(fit_pages(paged(None, [l for x in cur for l in letters[x]]))) <= 3:
            groups[-1] += cur  # a short tail joins the entry before it
        else:
            groups.append(cur)
        for i, g in enumerate(groups):
            name = PARTS[part] + "s" + (f" {g[0]}-{g[-1]}" if len(groups) > 1 and len(g) > 1 else
                                         f" {g[0]}" if len(groups) > 1 else "")
            path = f"part_finder/{part}" + (f"_{g[0].lower()}" if len(groups) > 1 else "")
            out[path] = (name, icon, None, paged(None, [l for x in g for l in letters[x]],
                                                 intro=intro if i == 0 else f"{PARTS[part]}s, traits {g[0]} to {g[-1]}."))
    return out


# ---------------------------------------------------------------- the Foundry

FUELS = [  # Productive Metalworks 1.15: what heats the Foundry, how hot, and what melting costs
    ("Lava", 1500, "0.2 mB of lava for each mB melted"),
    ("Soul lava (Allthemodium)", 3000, "0.1 mB for each mB melted"),
    ("Powered heating coil", 1500, "30 FE for each mB melted"),
    ("High-powered heating coil", 3000, "40 FE for each mB melted"),
]


def foundry_entries():
    temps = melting_temperatures()
    hot = {}
    for m, t in temps.items():
        if t > 1500:
            hot.setdefault(t, set()).add(name_of(m))
    hot_lines = []
    for t, names in sorted(hot.items()):
        names = sorted(names)
        for k in range(0, len(names), 8):
            hot_lines.append(f"$(hot)$(l){t}:$() {listed(names[k:k + 8])}")
    stage_temps = "".join(f"$(li){n}: $(hot){t}$()" for n, t in (("Early game", 800), ("Mid game", 1000), ("Late game", 1200), ("Endgame", 1500)))
    return {
        "foundry/heat": ("Heat and Fuel", "minecraft:lava_bucket", None, [
            {"type": "patchouli:text", "title": "Heat and Fuel", "text":
                "Every metal melts at a $(l)temperature$(): the Foundry's heat has to reach it. The heat comes from "
                "what fuels it:" + "".join(f"$(li){n}: $(hot){t}$()" for n, t, _ in FUELS)},
            {"type": "patchouli:text", "text":
                "Melting costs fuel for every mB that comes out:" + "".join(f"$(li){n}: {c}" for n, _, c in FUELS) +
                "$(br2)So a block costs nine times what an ingot does."},
            {"type": "patchouli:text", "text":
                "Silent Crossroads' metals and gems melt at their stage's temperature:" + stage_temps +
                f"$(br2)A few hotter ones need soul lava or high-powered coils: see $(l:{NS}:foundry/hot)Hot Metals$(/l). "
                "An alloy melts at its hottest metal's temperature."}]),
        "foundry/hot": ("Hot Metals", "productivemetalworks:high_powered_heating_coil", None, paged(
            "Hot Metals", hot_lines, 9,
            "These melt above 1500, out of reach of lava and powered coils: use soul lava or high-powered heating "
            "coils (3000). Only the ones your pack has can be made.")),
        "foundry/wont_melt": ("When Something Won't Melt", "minecraft:barrier", None, text(
            "Check, in order:$(li)$(l)Heat:$() is the Foundry hot enough? See Hot Metals.$(li)$(l)Fuel at once:$() the "
            "Foundry only starts on an item when it can pay the whole item's fuel in one go.",
            "With powered coils an ingot needs 2,700 FE stored, a block 24,300 FE (high-powered: 3,600 and 32,400). "
            "A capacitor holds 40,000. If ingots keep melting while power trickles in, a block can wait forever: "
            "let the capacitors fill. With lava, a block needs 162 mB of lava in the fuel tank.",
            "$(li)$(l)Room:$() the tank needs space for everything the item makes (810 mB for a block).$(li)$(l)Its "
            "mods:$() an alloy and its block only exist with all of the alloy's mods installed.$(br2)Stuck? Craft the "
            "block back into nine ingots: those always fit.",
            "Other mods' or a pack's recipes can't melt Silent Crossroads' metals colder than their own temperature, "
            "so a hotter Foundry is the only way.")),
        "foundry/amounts": ("Amounts and Casts", "productivemetalworks:ingot_cast", None, text(
            "How much metal comes out:$(li)Nugget: 10 mB$(li)Ingot: 90 mB$(li)Block: 810 mB$(li)Gem: 100 mB$(li)Gem "
            "block: 900 mB$(li)Raw ore: 2 ingots' worth",
            "Pour it back out with the $(l)Foundry Tap$() onto a $(l)casting table$() with a cast (ingot, nugget or "
            "gem) or into a $(l)casting basin$() for a block. Casts are kept.$(br2)Silent Gear Metalworks' part casts "
            "make Silent Gear parts straight from molten metal, molten alloys included.",
            f"Silent Crossroads' alloys melt into their own molten alloy. You can also mix one in the "
            f"$(l:{NS}:gear_forge/mixing)Gear Forge$(/l) from its metals.")),
    }


# ---------------------------------------------------------------- Set Bonuses

def bonus_entries():
    import bonuses
    halves = []
    metals_of = {}
    for metal, half in bonuses.METAL_HALF.items():
        metals_of.setdefault(half, []).append(name_of(metal))
    for hid, (hname, fn) in bonuses.HALVES.items():
        levels = "".join(f"$(li){bonuses.ROMAN[l]}: {fn(l)[1]}" for l in range(1, 6))
        by = sorted(metals_of.get(hid, []))
        halves.append({"type": "patchouli:text", "title": hname, "text":
                       levels + (f"$(br2)$(l)From:$() {listed(by[:8])}{' and more' if len(by) > 8 else ''}." if by else "")})
    combo_lines = [f"$(l){name}$() ({trait_name(a)} + {trait_name(b)}, {'worn' if worn else 'held'}): {desc}."
                   for _cid, name, a, b, worn, _eff, desc in bonuses.COMBOS]
    coat_lines = [f"$(l){name_of(m)}:$() {desc}." for m, (_eff, desc) in bonuses.COAT_SETS.items()]
    metal_lines = [f"$(l){name_of(x['id'])}:$() {bonuses.HALVES[x['half']][0]} {bonuses.ROMAN[x['level']]}"
                   for x in sorted(METAL_SETS.values(), key=lambda x: (-x["difficulty"], name_of(x["id"])))]
    return {
        "bonuses/overview": ("How Set Bonuses Work", "minecraft:netherite_chestplate", None, text(
            "Four kinds of bonus come from putting the right gear together:$(li)$(l)Alloy sets:$() a full set of armor "
            "whose plates are all one Crossroads alloy.$(li)$(l)Metal sets:$() a full set of one hard-to-get mod "
            "metal or gem.$(li)$(l)Coating sets:$() four armor pieces coated with the same "
            "spirit or primal crystal.$(li)$(l)Trait combos:$() two traits on one piece of gear.",
            "$(l)Alloy sets:$() each metal in the alloy brings a $(l)half$() of the set bonus (Ember, Frost, Arcane and "
            "so on). Two metals that bring the same half make it a level stronger, and a higher-tier alloy starts "
            "higher.$(br2)Every alloy's page in this book lists its set bonus, and so does its armor's tooltip.",
            "Bonuses switch on as you put the pieces on, and off as you take them off. Turn any of them off, or "
            "scale them, in the server config.")),
        "bonuses/halves": ("Bonus Halves", "minecraft:gold_ingot", None,
                           [{"type": "patchouli:text", "text":
                             "Every half by level, and the metals that bring it. A set's halves add up: an alloy of "
                             "fire and ice metals gets both Ember and Frost."}] + halves),
        "bonuses/metal_sets": ("Metal Sets", "minecraft:netherite_ingot", None, paged(
            "Metal Sets", metal_lines, 6,
            "A full set of armor whose plates are all one of these metals or gems gives that half on its own, "
            "stronger the harder the material is to get. Alloys bring two or more halves, so they stay the better "
            "sets. Only materials whose mod is installed can be made.")),
        "bonuses/combos": ("Trait Combos", "minecraft:blaze_powder", None, paged(
            "Trait Combos", combo_lines, 3,
            "Two traits on the same piece, from any of its parts. Held: tools and weapons in your main hand. Worn: "
            "each armor piece that has both. The first time one is on, you'll get a toast and it joins the Trait "
            "Combos advancement tab.")),
        "bonuses/coating_sets": ("Coating Sets", "minecraft:amethyst_shard", "|mod:malum,mod:thaumaturge", paged(
            "Coating Sets", coat_lines, 4,
            "All four armor pieces coated with the same Malum spirit or Thaumaturge primal crystal, whatever the "
            "plates are made of.")),
    }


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
            "each stage, and the material's stats sit on the same ladder as Silent Gear's own metals.",
            "$(l)In this book:$()"
            f"$(li)$(l:{NS}:basics/gear_shading)Gear Shading$(/l): how your gear looks"
            "$(li)Materials by Mod: every material, mod by mod"
            "$(li)Crossroads Alloys: one page per alloy"
            f"$(li)$(l:{NS}:bonuses/overview)Set Bonuses$(/l): sets, coatings and combos"
            "$(li)The Foundry and the Gear Forge (with Productive Metalworks)"
            "$(li)Add-on Gear and the Drill")),
        "basics/whats_new": ("What's New", "minecraft:writable_book", None, text(
            "$(l)0.38.1:$() ore rarity, mob drop chances and boss drop amounts are measured from the mods' own files, "
            "so each material's difficulty follows how plentiful its source really is.$(br2)"
            "$(l)0.38$(), the first release since 0.36.4.$(br2)$(l)Gear shading:$() every part of Silent Gear gear is "
            "shaded in the colours of what it's made of, with vanilla-style shapes, on held, worn and flying gear. See "
            f"$(l:{NS}:basics/gear_shading)Gear Shading$(/l).",
            "$(l)Traits reworked:$() no copies, every supported mod has a mechanic of its own, every material carries a "
            "Crossroads trait, levels follow how hard a material is to get, and fletchings and bowstrings work.$(br2)"
            "$(l)Alloys$() inherit their metals' traits, plus a fusion trait of their own. Ten new alloys, from Kinetic "
            "Brass to Radiant Nitro.",
            "$(l)18 more mods:$() Galosphere, Deep Aether, Nature's Aura, Create: New Age, Create Big Cannons, Modern "
            "Industrialization, the reactor mods, Apotheosis, Eternal Starlight, Ad Astra and more.$(br2)$(l)New parts:"
            "$() bindings, grips, bowstrings, fletchings and linings from 46 materials.",
            "$(l)Balance:$() every material is as strong as it is hard to get, with its difficulty in this book and in "
            "JEI or EMI.$(br2)"
            f"$(l)Set bonuses:$() full sets of one hard metal and new trait combos. See $(l:{NS}:bonuses/overview)Set "
            "Bonuses$(/l).",
            f"$(l)This book:$() the $(l:{NS}:part_finder/overview)Part Finder$(/l) (which materials give a trait on each "
            "part), Materials by Mod, Set Bonuses and The Foundry.$(br2)$(l)Advancements:$() a Progression line, from "
            "your first material to the very top.")),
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
        "gear_forge/building": ("Building the Gear Forge", f"{NS}:gear_forge_controller", "mod:productivemetalworks", [
            {"type": "patchouli:text", "text":
                "Mixes molten metals from the $(l)Foundry$() into alloys: a 3x3 basin, two blocks high, built against "
                "the Foundry's wall.$(br2)$(l)You'll need:$()"
                "$(li)25 Gear Forge Bricks (7 crafts)"
                "$(li)an Anvil and a Bucket"
                "$(li)a Foundry with a Foundry Drain"},
            {"type": "patchouli:multiblock", "name": "Gear Forge", "multiblock": {
                "pattern": [["BBBW", "B_LD", "BCBW"], ["BBBW", "B0BW", "BBBW"]],
                "mapping": {"B": f"{NS}:gear_forge_bricks", "0": f"{NS}:gear_forge_bricks",
                            "L": f"{NS}:gear_forge_link", "C": f"{NS}:gear_forge_controller[facing=south]",
                            "D": "productivemetalworks:gray_foundry_drain[facing=west]",
                            "W": "productivemetalworks:gray_fire_bricks"}},
             "text": "On the right: the Foundry's wall and its drain. Press $(l)Visualize$() to see it in the world."},
            {"type": "patchouli:text", "title": "Step by Step", "text":
                "$(hot)$(l)1.$() Build your Foundry first, with a Foundry Drain where the Gear Forge will go."
                "$(br2)$(hot)$(l)2.$() Lay a 3x3 floor of Gear Forge Bricks against the wall, one block below the "
                "drain."
                "$(br2)$(hot)$(l)3.$() On it, build a ring of 8 blocks. Leave the middle open: that's the basin."},
            {"type": "patchouli:text", "text":
                "$(hot)$(l)4.$() The ring block touching the drain is the $(l)Gear Forge Link$(). The rest are "
                "bricks."
                "$(br2)$(hot)$(l)5.$() The $(l)Controller$() takes the middle of a side, not a corner. Place it "
                "from outside so it faces you."
                "$(br2)$(hot)$(l)6.$() Right-click it. The line at the bottom of its screen says what's next."},
            {"type": "patchouli:text", "title": "If It Won't Work", "text":
                "$(l)Structure not complete:$()"
                "$(li)all 9 floor blocks are Gear Forge Bricks (Fire Bricks don't count)"
                "$(li)the middle of the ring is empty: no torch, block or fluid"
                "$(li)the corners are filled"
                "$(li)the Controller sits in the middle of a side, facing out"},
            {"type": "patchouli:text", "text":
                "$(l)No Foundry Drain next to a Link:$() the Link has to touch the drain itself, above, below or beside "
                "it, and the Foundry has to be formed.$(br2)$(l)No Silent Gear metals in the Foundry:$() melt some "
                "first. Only metals Silent Gear uses show up in the list."},
            {"type": "patchouli:crafting", "recipe": f"{NS}:gear_forge_bricks", "recipe2": f"{NS}:gear_forge_controller"},
            {"type": "patchouli:crafting", "recipe": f"{NS}:gear_forge_link",
             "text": "The Link passes molten metal between the drain and the basin. A Gear Forge can have more than one."}]),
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
        **material_entries(),
        **foundry_entries(),
        **bonus_entries(),
        **part_finder_entries(),
    }


# ---------------------------------------------------------------- keeping text on the page

ADVANCE = {**{c: 6 for c in map(chr, range(32, 127))}, **dict.fromkeys("i!,.:;|'", 2), "l": 3,
           **dict.fromkeys("It[] ", 4), **dict.fromkeys('fk<>(){}"*', 5), "@": 7, "~": 7}
PAGE_LINES = {"patchouli:text": 16, "patchouli:spotlight": 12, f"{NS}:gear_preview": 12}


def text_lines(text, width=114):
    """About how many lines Patchouli wraps this text to on a 116 px page, with vanilla font advances."""
    text = text.replace("$(br2)", "\n\n").replace("$(br)", "\n").replace("$(li)", "\n•  ")
    text = re.sub(r"\$\([^)]*\)", "", text)
    n = 0
    for para in text.split("\n"):
        cur, n = 0, n + 1
        for word in para.split(" "):
            w = sum(ADVANCE.get(c, 6) for c in word)
            if cur and cur + 4 + w > width:
                n, cur = n + 1, w
            else:
                cur += (4 if cur else 0) + w
    return n


def page_room(page, first):
    room = PAGE_LINES.get(page["type"], 99)
    if page["type"] == "patchouli:text" and (first or page.get("title")):
        room -= 2
    return room


def fit_pages(pages):
    """Splits any text page that would run off the bottom, at a blank line, a list item or a sentence."""
    out = []
    for page in pages:
        first = not out
        # a page's own flag and advancement lock go with it onto the pages its text runs over to
        carry = {k: page[k] for k in ("flag", "advancement") if k in page}
        if page["type"] != "patchouli:text" and "text" in page and text_lines(page["text"]) > page_room(page, first):
            # a page with a picture (spotlight, gear preview) keeps what fits under it, cut at a blank line, a line
            # break or a sentence; the rest goes on text pages after it
            room = page_room(page, first)
            bits = [b for b in re.split(r"(\$\(br2\)|\$\(br\)|(?<=\. ))", page["text"]) if b]
            head = ""
            for i, b in enumerate(bits):
                if head and b not in ("$(br2)", "$(br)") and text_lines((head + b).rstrip()) > room:
                    break
                head += b
            else:
                i = len(bits)
            rest = "".join(bits[i:])
            head = re.sub(r"(\$\(br2?\))+$", "", head.rstrip())
            if text_lines(head) > room:
                print(f"  too long ({page['type']}): {page.get('title') or page['text'][:50]!r}")
            out.append({**page, "text": head})
            rest = re.sub(r"^(\$\(br2?\))+", "", rest.strip())
            if rest:
                out.extend(fit_pages([{"type": "patchouli:text", "text": rest, **carry}]))
            continue
        if page["type"] != "patchouli:text" or text_lines(page["text"]) <= page_room(page, first):
            out.append(page)
            continue
        bits = re.split(r"(\$\(br2\)|(?=\$\(li\))|(?=\$\(br\))|(?<=\. ))", page["text"])
        cur, head = "", True
        pieces = [b for b in bits if b]
        for b in pieces:
            trial = cur + b
            room = page_room(page if head else {"type": "patchouli:text"}, first and head)
            if cur and text_lines(trial.rstrip()) > room and b != "$(br2)":
                new = {**page, "text": re.sub(r"(\$\(br2\))+$", "", cur.rstrip())} if head else \
                    {"type": "patchouli:text", "text": re.sub(r"(\$\(br2\))+$", "", cur.rstrip()), **carry}
                out.append(new)
                cur, head = ("" if b == "$(br2)" else re.sub(r"^\$\(br\)", "", b)), False
            else:
                cur = trial
        if cur.strip():
            out.append({**page, "text": cur.strip()} if head else
                       {"type": "patchouli:text", "text": re.sub(r"^(\$\(br2\))+", "", cur.strip()), **carry})
    return out


# ---------------------------------------------------------------- icons that are always safe to load
# Patchouli reads every entry's and category's icon when the book loads, hidden ones too, and logs a warning for each
# item that isn't in the game. So an icon from another mod (or one of our items that only exists with other mods)
# is given as a texture instead: tools/guide_icons.json maps those items to their textures (from the mods' jars).
ICON_TEXTURES = None
VANILLA_MISSING = {"minecraft:creaking_heart", "minecraft:resin_clump", "minecraft:resin_brick", "minecraft:pale_oak_log"}  # 1.21.4 items a backport mod adds under the minecraft namespace


def safe_icon(icon, fallback="minecraft:book"):
    global ICON_TEXTURES
    if ICON_TEXTURES is None:
        ICON_TEXTURES = json.load(open(os.path.join(os.path.dirname(__file__), "guide_icons.json")))
    if icon.endswith(".png"):
        return icon
    ns, path = icon.split(":", 1)
    if icon in VANILLA_MISSING:
        return fallback
    if ns in ("minecraft", "silentgear"):
        return icon
    if ns == NS:
        alloy = path[:-len("_ingot")] if path.endswith("_ingot") else None
        if alloy and any(a.id == alloy for a in ALLOYS):
            return f"{NS}:textures/item/alloy/{alloy}.png"
        if path.startswith("gear_forge"):
            return f"{NS}:textures/gui/guide_icon_gear_forge.png"
        return icon
    return ICON_TEXTURES.get(icon) or fallback


def book():
    out = os.path.join(ROOT, f"assets/{NS}/patchouli_books")
    if os.path.isdir(out):
        shutil.rmtree(out)
    write(f"data/{NS}/patchouli_books/guide/book.json", {
        # short enough for the nameplate; Patchouli shows "Nth Edition" instead of the subtitle when version > 0
        "name": "Crossroads Guide",
        "subtitle": "Silent Crossroads",
        "landing_text": "Forge notes for $(l)Silent Gear$(): your pack's materials, Crossroads alloys, set bonuses, "
                        f"the Foundry and more.$(br2)New here? Start with $(l:{NS}:basics/overview)Getting Started$(/l).",
        "version": 0, "use_resource_pack": True, "show_progress": True, "i18n": False,
        # the look: tools/guide_theme.py draws the textures
        "model": f"{NS}:guide_book",
        "book_texture": f"{NS}:textures/gui/guide_book.png",
        "filler_texture": f"{NS}:textures/gui/guide_filler.png",
        "crafting_texture": f"{NS}:textures/gui/guide_crafting.png",
        "text_color": "2E2923", "header_color": "7A3412", "nameplate_color": "FFD9A0",
        "link_color": "1F6A80", "link_hover_color": "D0601E",
        "progress_bar_color": "E0802E", "progress_bar_background": "3A4352",
        "open_sound": "minecraft:block.smithing_table.use", "flip_sound": "minecraft:item.book.page_turn",
        "macros": {"$(hot)": "$(#C0501A)", "$(cool)": "$(#2A6F8A)", "$(metal)": "$(#5A6475)"}, "creative_tab": f"{NS}:main"})
    for cid, (name, desc, icon, sort, flag, parent) in CATEGORIES.items():
        cat = {"name": name, "description": desc, "icon": safe_icon(icon), "sortnum": sort}
        if flag:
            cat["flag"] = flag
        if parent:
            cat["parent"] = f"{NS}:{parent}"
        write(f"assets/{NS}/patchouli_books/guide/en_us/categories/{cid}.json", cat)
    for i, (path, (name, icon, flag, pages, *lock)) in enumerate(entries().items()):
        cat_icon = CATEGORIES.get(path.split("/")[0], (None, None, "minecraft:book"))[2]
        entry = {"name": name, "icon": safe_icon(icon, safe_icon(cat_icon)), "category": f"{NS}:{path.split('/')[0]}",
                 "sortnum": i, "pages": fit_pages(pages)}
        if flag:
            entry["flag"] = flag
        if lock:
            entry["advancement"] = lock[0]
        write(f"assets/{NS}/patchouli_books/guide/en_us/entries/{path}.json", entry)
    # the item tags whose pages show only when they have items (compat/PatchouliFlags.java reads this)
    write(f"assets/{NS}/guide_tags.json", sorted(GUIDE_TAGS))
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


def progress_advancements():
    """Progression: a material from each difficulty band (the balance scores, difficulty_info.py), a Crossroads alloy
    of each stage, every stage of alloy, and a full set of armor with a set bonus (awarded by bonus/BonusEngine.java).
    The band and stage item tags list each material's own ingredient, every entry optional."""
    import difficulty_info
    bands = {b: [] for b in range(1, 6)}
    for mid in sorted(set(difficulty_info.md.METALS) | set(difficulty_info.md.GEMS) | set(difficulty_info.md.CLOTH)
                      | set(difficulty_info.md.PARTS)):
        path = os.path.join(ROOT, f"data/{NS}/silentgear_materials/{mid}.json")
        if not os.path.exists(path):
            continue
        ing = json.load(open(path))["crafting"]["ingredient"]
        bands[difficulty_info.band(difficulty_info.md.difficulty(mid))].append("#" + ing["tag"] if "tag" in ing else ing["item"])
    for b, items in bands.items():
        write(f"data/{NS}/tags/item/progress/band_{b}.json",
              {"replace": False, "values": [{"id": i, "required": False} for i in sorted(set(items))]})
    names = [("band_1", "First Steps", "minecraft:copper_ingot", "an early-game"),
             ("band_2", "Getting Somewhere", "minecraft:iron_ingot", "a mid-game"),
             ("band_3", "Hard-Won", "minecraft:diamond", "a late-game"),
             ("band_4", "Endgame Material", "minecraft:netherite_ingot", "an endgame"),
             ("band_5", "The Very Top", "minecraft:nether_star", "one of the very hardest")]
    parent = "root"
    for i, (aid, title, icon, what) in enumerate(names):
        advancement(f"progress/{aid}", parent, icon, title,
                    f"Get {what} Silent Gear material",
                    {"material": has(f"#{NS}:progress/{aid}")}, frame="challenge" if i == 4 else "goal" if i == 3 else "task")
        parent = f"progress/{aid}"
    # alloys by stage, from their scores: early (up to 2.75), mid (3 to 3.75), late (4 to 4.75), endgame (5)
    stages = {"early": [], "mid": [], "late": [], "endgame": []}
    for a in ALLOYS:
        d = difficulty_info.info(a.id)["d"]
        stages["early" if d <= 2.75 else "mid" if d <= 3.75 else "late" if d < 5 else "endgame"].append(a.id)
    parent = "first_alloy"
    titles = {"early": ("Common Ground", "minecraft:copper_ingot"), "mid": ("Crossroads Smith", "minecraft:gold_ingot"),
              "late": ("Master Alloyer", "minecraft:diamond"), "endgame": ("Beyond the Crossroads", "minecraft:nether_star")}
    for stage, ids in stages.items():
        write(f"data/{NS}/tags/item/progress/alloy_{stage}.json",
              {"replace": False, "values": [{"id": f"{NS}:{i}_ingot", "required": False} for i in ids]})
        title, icon = titles[stage]
        advancement(f"progress/alloy_{stage}", parent, icon, title,
                    {"early": "Get an early-game", "mid": "Get a mid-game", "late": "Get a late-game",
                     "endgame": "Get an endgame"}[stage] + " Crossroads alloy ingot",
                    {"alloy": has(f"#{NS}:progress/alloy_{stage}")}, frame="goal" if stage == "endgame" else "task")
        parent = f"progress/alloy_{stage}"
    advancement("progress/every_road", "progress/alloy_endgame", "minecraft:compass", "Every Road",
                "Get a Crossroads alloy of every stage: early, mid, late and endgame",
                {s: has(f"#{NS}:progress/alloy_{s}") for s in stages}, frame="challenge", all_of=True)
    # full sets: awarded by the bonus engine the first time one is on (impossible criteria here)
    advancement("progress/full_metal_set", "progress/band_3", "minecraft:iron_chestplate", "Plated in Glory",
                "Wear a full set of armor plated with one hard metal or gem that has a set bonus",
                {"worn": {"trigger": "minecraft:impossible"}}, frame="goal")
    advancement("progress/full_alloy_set", "first_alloy", "minecraft:golden_chestplate", "Alloyed Head to Toe",
                "Wear a full set of armor plated with one Crossroads alloy, for its set bonus",
                {"worn": {"trigger": "minecraft:impossible"}}, frame="goal")


def combo_advancements():
    """Trait Combos tab: each combo is found the first time it's on (BonusEngine awards it), hidden until then, with
    a toast; the tab fills in as you find them."""
    import bonuses
    advancement("combos/root", None, "minecraft:blaze_powder", "Trait Combos",
                "Put two matching traits on one piece of gear to find a combo", {"tick": {"trigger": "minecraft:tick"}})
    for cid, name, a, b, worn, _eff, desc in bonuses.COMBOS:
        advancement(f"combos/{cid}", "combos/root", "minecraft:iron_chestplate" if worn else "minecraft:iron_sword",
                    f"Combo found: {name}",
                    f"{trait_name(a)} + {trait_name(b)}, {'worn' if worn else 'held'}: {desc}",
                    {"found": {"trigger": "minecraft:impossible"}}, frame="goal", hidden=True, announce=False)
    return len(bonuses.COMBOS)


def main():
    book()
    advancements()
    progress_advancements()
    combos = combo_advancements()
    print(len(entries()), f"guide entries, {5 + 1 + len(ALLOYS) + 1 + 12 + combos} advancements")


if __name__ == "__main__":
    main()
