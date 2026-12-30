"""How plentiful each material's source really is, for metal_difficulty.py, from tools/source_data.json (read from the
mods' jars by tools/read_sources.py, 2026-12).

1. Ores: an ore's rarity is measured instead of labelled common, uncommon or rare. The amount of the material a chunk
   holds (veins per chunk x vein size, the share of veins that land in solid ground for Overworld ores, less the
   blocks dropped for touching a cave, x what one ore block drops, turned into the material: 8 Cthonic Gold fragments
   make one Cthonic Gold) is set against vanilla's iron (common, 1.0) and diamond (rare, 2.0) measured the same way,
   on a log scale. Its recipe takes a tag, so the most plentiful mod's ore counts. The data refines the hand-checked
   label: at most 0.75 from it, and within 0.75..3. Only Overworld ores are measured: the yardstick is the
   Overworld's (its caves and open air), and other dimensions' ores keep their labels and their dimension's score.
2. Mob drops: how many drop per kill (without Looting) moves the score: 0.25 for each halving below one a kill (a
   one-in-five drop scores +0.5 at most), down to -0.25 for two or more a kill. A mob that spawns in 8 biomes or
   fewer (from its spawn list, when its mod has one in data) adds 0.25.
3. Amounts: a boss drop that gives a lot per kill counts a little easier and one that gives little a little harder,
   against 8 a kill (about a chestplate): 0.25 per halving or doubling, at most 0.25 either way. Ores and mob drops
   count their amounts in 1 and 2.

A material with no data (its mod isn't in the test pack, its ore is made in code, or its item isn't what drops) keeps
the old way, and NOTES says why where a match was checked by hand.
"""
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_DATA = None
_INDEX = None

# blocks that match a material's name but aren't its ore (checked by hand)
NOT_ORE = {"raw_iridium_block", "darkstone", "runic_darkstone", "rockite_coal_ore", "rockite_copper_ore",
           "rockite_diamond_ore", "rockite_gold_ore", "rockite_iron_ore", "rockite_lapis_ore", "tanzanite_ore",
           "deepslate_tanzanite_ore", "end_tanzanite_ore", "nether_tanzanite_ore"}
# ores this can't measure fairly (checked by hand): the material's main source makes its ore in code, so only a smaller
# second source shows in the data
NOT_MEASURED = {
    "cinnabar": "Thaumaturge makes its own cinnabar ore in code (quicksilver's source); only All the Ores' shows",
    "noctis_rozuli": "Evolved Mekanism places its ore with Mekanism's own feature type, which the data can't read",
}
# how far a measured ore may move from its hand-checked label (common, uncommon, rare): the data refines the label
MAX_MOVE = 0.75
# a material's ore under another name
ORE_NAME = {"dark_gem": "dark_ore", "raw_brilliance": "brilliant_", "regalium": "regalium_ore",
            "utherium": "utherium_ore", "iesnium": "iesnium_ore",
            # 0.39: RFTools' shard ore has no "_shard"; fossil ore drops relic scrap and (rarely) scarab gems
            "dimensional_shard": "dimensionalshard_", "relic_scrap": "fossil_ore", "scarab_gem": "fossil_ore",
            "jade": "jade_ore"}
MIN_ORE, MAX_ORE = 0.75, 3.0
REF_PER_KILL_BOSS = 8.0


def data():
    global _DATA, _INDEX
    if _DATA is None:
        p = os.path.join(HERE, "source_data.json")
        _DATA = json.load(open(p)) if os.path.exists(p) else {}
        _INDEX = json.load(open(os.path.join(HERE, "material_index.json")))
    return _DATA


def item_of(mid):
    data()
    it = (_INDEX.get(mid) or {}).get("item")
    return it if it and not it.startswith("#") else None


def _yield(drop, n, item, key=None):
    """How much of item n of drop make."""
    d = data()
    if drop == item:
        return n
    dpath = drop.split(":")[1]
    for c in d.get("conversions", {}).get(item, []):
        if c["from"] == drop:
            return n * c["out"] / c["n"]
    if dpath.startswith("raw_"):
        return n  # raw ore smelts into one
    if key and (dpath == key or dpath in (key + "_gem", key + "_crystal", key + "_shard", key + "_ingot")):
        return n  # another mod's item of the same tag
    return 0.0


def ore_key(mid):
    return ORE_NAME.get(mid, mid.replace("_ingot", "").replace("_gem", "").replace("_shard", ""))


def ore_blocks(mid, item):
    """Every mod's ore for the material: its recipe takes a tag (c:gems/sapphire...), so any mod's ore counts."""
    d = data()
    key = ore_key(mid)
    out = []
    for b in d.get("block_drops", {}):
        path = b.split(":")[1]
        if key in path and path not in NOT_ORE and not path.endswith("_block"):
            out.append(b)
    return out


# ore blocks of another dimension than the material's (a mod's Nether, End and Other-dimension copies of its ore)
DIM_PREFIX = {"nether_": "nether", "end_": "end", "other_": "other"}
ORE_DIM = {"allthemodium:vibranium_ore": "nether", "allthemodium:unobtainium_ore": "end",
           "rftoolsbase:dimensionalshard_nether": "nether", "rftoolsbase:dimensionalshard_end": "end"}


def in_dim(block, dim):
    path = block.split(":")[1]
    own = ORE_DIM.get(block) or next((d for p, d in DIM_PREFIX.items() if path.startswith(p)), "overworld")
    return own == dim or (dim not in ("overworld", "nether", "end", "other") and own == "overworld")


def ore_amount(blocks, item, overworld=True, namespaces=None, key=None):
    d = data()
    total = 0.0
    for pid, f in d.get("ore_features", {}).items():
        if not f["used"]:
            continue
        if namespaces and pid.split(":")[0] not in namespaces:
            continue
        hit = [b for b in f["blocks"] if b in blocks]
        if not hit:
            continue
        per_block = max(sum(_yield(drop, n, item, key) for drop, n in d["block_drops"].get(b, {}).items()) or
                        (1.0 if item.split(":")[1] in b else 0.0) for b in hit)
        # a block that would touch a cave is dropped with the feature's discard chance (diamond's are 0.5 to 1)
        total += f["veins"] * f["size"] * (f["solid"] if overworld else 1.0) * per_block * (1 - f.get("discard", 0.0))
    return total


_REF = None


def reference():
    """Vanilla iron and diamond: items per chunk, measured like every ore."""
    global _REF
    if _REF is None:
        iron = ore_amount(["minecraft:iron_ore", "minecraft:deepslate_iron_ore"], "minecraft:raw_iron",
                          namespaces={"minecraft"})
        diamond = ore_amount(["minecraft:diamond_ore", "minecraft:deepslate_diamond_ore"], "minecraft:diamond",
                             namespaces={"minecraft"})
        _REF = (iron, diamond)
    return _REF


def ore_base(mid, dim, label=2.0):
    """The ore's measured rarity score (in place of common 1, uncommon 1.5, rare 2), or None without data."""
    item = item_of(mid)
    if not item:
        return None
    amount = measured_amount(mid, item, dim)
    if not amount:
        return None
    iron, diamond = reference()
    score = 1.0 + math.log(iron / amount) / math.log(iron / diamond)
    lo, hi = label - MAX_MOVE, label + MAX_MOVE
    return round(max(MIN_ORE, lo, min(MAX_ORE, hi, score)) * 4) / 4


def measured_amount(mid, item, dim):
    """Per chunk, from the most plentiful mod's ore (a pack with that mod has at least that much), or None."""
    if mid in NOT_MEASURED or dim != "overworld":
        return None  # other dimensions keep their labels: the yardstick (vanilla iron and diamond) is the Overworld's
    blocks = [b for b in ore_blocks(mid, item) if in_dim(b, dim)]
    by_mod = {}
    for b in blocks:
        by_mod.setdefault(b.split(":")[0], []).append(b)
    best = max([ore_amount(bs, item, overworld=(dim == "overworld"), namespaces={ns}, key=ore_key(mid))
                for ns, bs in by_mod.items()] or [0.0])
    return best or None


# loot tables that aren't a plain mob: rare variants (Antarchy's glimmers), tables injected into another mob's, copies
# and a boss's extra parts
NOT_A_MOB = ("glimmer", "additional", "addition", "inject", "_copy", "_head", "true_form")


def best_drop(item):
    """The mob that drops the most per kill: of the item's own mod when one of its mobs drops it (an Ender Pearl from
    the Lich doesn't make Ender Pearls a boss drop). Vanilla items have other ways to get them, so they have none."""
    if item.startswith("minecraft:"):
        return None
    d = data()
    rows = [r for r in d.get("drops", {}).get(item, []) if not any(x in r["mob"] for x in NOT_A_MOB)]
    own = [r for r in rows if r["mob"].split(":")[0] == item.split(":")[0]]
    rows = own or rows
    return max(rows, key=lambda r: r["per_kill"]) if rows else None


def mob_adjust(mid):
    """A mob drop's change from how many drop per kill and where the mob spawns, or None without data."""
    item = item_of(mid)
    best = best_drop(item) if item else None
    if not best:
        return None
    adj = max(-0.25, min(0.5, 0.25 * math.log2(1.0 / max(best["per_kill"], 1e-6))))
    biomes = data().get("spawns", {}).get(best["mob"])
    if biomes and len(biomes) <= 8:
        adj += 0.25
    return round(adj * 4) / 4


def boss_adjust(mid):
    """A boss drop's change from how many it gives per kill, or None without data."""
    item = item_of(mid)
    best = best_drop(item) if item else None
    if not best:
        return None
    adj = max(-0.25, min(0.25, 0.25 * math.log2(REF_PER_KILL_BOSS / max(best["per_kill"], 1e-6))))
    return round(adj * 4) / 4


def explain(mid, source, detail):
    """One line for the report: what was measured."""
    item = item_of(mid)
    if source == "ore":
        if detail[0] != "overworld":
            return "not measured: not an Overworld ore"
        if mid in NOT_MEASURED:
            return "not measured: " + NOT_MEASURED[mid]
        amount = measured_amount(mid, item, detail[0]) if item else None
        if not amount:
            return "no ore data"
        iron, diamond = reference()
        return f"{amount:.1f} per chunk (iron {iron:.0f}, diamond {diamond:.0f})"
    best = best_drop(item) if item else None
    if not best:
        return "no drop data"
    biomes = data().get("spawns", {}).get(best["mob"])
    where = f", spawns in {len(biomes)} biomes" if biomes else ""
    return f"{best['per_kill']:g} a kill from {best['mob']}{where}"
