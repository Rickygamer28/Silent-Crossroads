"""0.35: more of the pack's crafting items as part materials, and Malum's spirits and Thaumaturge's primal vis
crystals as ring settings and coatings.

Same format and stat steps as compat_018.py (tips, coatings, bindings, linings and fletchings by stage). Silent Gear
only has settings on rings, bracelets and necklaces, so the spirits and crystals are settings there and coatings on
tools and armor; a full armor set coated with one spirit or crystal adds its own bonus (bonus/SpiritSets.java).

Item ids and colors come from the mods' jars (spirits and crystals are tinted in game, so their colors are the
mods' aspect colors).
"""
from compat_018 import BIND, COAT, FLETCH, TIP

# id: (name, color, categories, items, stage, {part: [traits]})
P = {
    # ---- coatings
    "chaos_fragment": ("Chaos Fragment", 0xFF5A0A18, ["gem", "endgame"],
                       ["draconicevolution:medium_chaos_frag", "draconicevolution:large_chaos_frag"], "L",
                       {"coating": ["void_ward", "mighty-1"], "tip": ["mighty-1", "sc:chaos_strike-1"]}),
    "antimatter": ("Antimatter", 0xFFE081DE, ["synthetic", "endgame"], ["mekanism:pellet_antimatter"], "X",
                   {"coating": ["sc:radiation_shield", "void_ward", "accelerate"]}),
    "pewter_inlay": ("Pewter Inlay", 0xFF8A8A80, ["metal", "basic"], ["eidolon_repraised:pewter_inlay"], "E",
                     {"coating": ["holy", "sc:chant_ward"]}),
    # ---- tips
    "ember_shard": ("Ember Shard", 0xFFE55108, ["gem", "basic"], ["embers:ember_shard"], "E",
                    {"tip": ["sc:emberforged", "fiery"]}),
    "spikey_claws": ("Spikey Claws", 0xFF767575, ["organic", "intermediate"], ["evilcraft:spikey_claws"], "M",
                     {"tip": ["jagged", "sharp"]}),
    # ---- Tide's fishing lines: a bow-string ladder from plain line to diamond
    "fishing_line": ("Fishing Line", 0xFFA6B2C8, ["fiber", "basic"], ["tide:fishing_line"], "E",
                     {"binding": ["flexible"], "cord": []}),
    "copper_line": ("Copper Line", 0xFFC56241, ["fiber", "metal", "basic"], ["tide:copper_line"], "E",
                    {"binding": ["flexible", "malleable"], "cord": []}),
    "iron_line": ("Iron Line", 0xFF929292, ["fiber", "metal", "intermediate"], ["tide:iron_line"], "E",
                  {"binding": ["flexible", "sturdy"], "cord": []}),
    "golden_line": ("Golden Line", 0xFFF4D63E, ["fiber", "metal", "intermediate"], ["tide:golden_line"], "M",
                    {"binding": ["flexible", "brilliant"], "cord": []}),
    "diamond_line": ("Diamond Line", 0xFF5EE2D4, ["fiber", "gem", "advanced"], ["tide:diamond_line"], "M",
                     {"binding": ["flexible", "lustrous"], "cord": []}),
    # ---- bindings and bow strings
    "twistytwig": ("Twistytwig", 0xFF6A5236, ["organic", "fiber", "basic"], ["undergarden:twistytwig"], "E",
                   {"binding": ["flexible", "organic"], "cord": []}),
    "esoteric_spool": ("Esoteric Spool", 0xFF5A3A6A, ["fiber", "advanced"], ["malum:esoteric_spool"], "M",
                       {"binding": ["flexible"], "cord": []}),
    "blank_thread": ("Blank Thread", 0xFF8A7A7C, ["fiber", "intermediate"], ["ars_nouveau:blank_thread"], "E",
                     {"binding": ["flexible"], "cord": []}),
    "warden_tendril": ("Warden Tendril", 0xFF036F71, ["organic", "fiber", "endgame"],
                       ["apothic_enchanting:warden_tendril"], "L",
                       {"binding": ["flexible", "sc:sculk_silence"], "cord": []}),
    # ---- grips and linings
    "tattered_cloth": ("Tattered Cloth", 0xFF615F5E, ["cloth", "basic"], ["eidolon_repraised:tattered_cloth"], "E",
                       {"binding": ["flexible", "sc:shade"], "grip": ["flexible"], "lining": ["flexible", "sc:chant_ward"]}),
    "wicked_weave": ("Wicked Weave", 0xFF474C9B, ["cloth", "advanced"], ["eidolon_repraised:wicked_weave"], "M",
                     {"binding": ["flexible", "cursed"], "grip": ["flexible", "cursed"], "lining": ["sc:chant_ward", "void_ward"]}),
    "hogskin": ("Hogskin", 0xFFCF856D, ["organic", "cloth", "basic"], ["irons_spellbooks:hogskin"], "E",
                {"binding": ["flexible"], "grip": ["flexible"], "lining": ["flexible", "sc:mana_well"]}),
    "tanned_leather": ("Tanned Leather", 0xFF65472E, ["organic", "cloth", "basic"], ["twilightforest:tanned_leather"],
                       "E", {"binding": ["flexible"], "grip": ["flexible"], "lining": ["flexible", "light"]}),
    "treated_leather": ("Treated Leather", 0xFF874820, ["organic", "cloth", "intermediate"],
                        ["twilightforest:treated_leather"], "M",
                        {"binding": ["flexible", "sturdy"], "grip": ["flexible", "sturdy"], "lining": ["flexible", "sturdy"]}),
    # ---- slime linings: a springy layer that softens falls
    "maze_slime": ("Maze Slime", 0xFF697168, ["organic", "intermediate"], ["twilightforest:maze_slime_ball"], "M",
                   {"binding": ["sc:binding"], "lining": ["bounce", "sc:slime_bounce"]}),
    "goo": ("Goo", 0xFF6E674E, ["organic", "basic"], ["undergarden:goo_ball"], "E",
            {"binding": ["sc:binding"], "lining": ["bounce", "sc:slime_bounce"]}),
    # ---- fletchings, a rod and a setting
    "wilden_wing": ("Wilden Wing", 0xFF5A4632, ["organic", "intermediate"], ["ars_nouveau:wilden_wing"], "M",
                    {"fletching": []}),
    "blue_crystal_fin": ("Blue Crystal Fin", 0xFF8BC3EF, ["organic", "advanced"], ["starcatcher:blue_crystal_fin"], "L",
                         {"fletching": []}),
    "fish_bone": ("Fish Bone", 0xFFF0EEDB, ["organic", "basic"], ["tide:fish_bone"], "E",
                  {"rod": ["flexible", "aquatic"]}),
    "lesser_soul_gem": ("Lesser Soul Gem", 0xFFD88AC5, ["gem", "advanced"], ["eidolon_repraised:lesser_soul_gem"], "M",
                        {"setting": ["mighty", "cure_wither"]}),
}

# ---- Malum spirits and Thaumaturge primal crystals: one trait each, on a ring setting and as a coating
SPIRITS = [  # (spirit, color, trait, second trait)
    ("sacred", 0xFFEE4A6E, "sacred_spirit", "holy"),
    ("wicked", 0xFFA03CD0, "wicked_spirit", "sc:weakening"),
    ("arcane", 0xFFE48AF0, "arcane_spirit", "lucky"),
    ("eldritch", 0xFF7A2DE0, "eldritch_spirit", "mighty"),
    ("aqueous", 0xFF3A6EE8, "aqueous_spirit", "swift_swim"),
    ("aerial", 0xFF4AE8D8, "aerial_spirit", "moonwalker"),
    ("earthen", 0xFF5AC83C, "earthen_spirit", "bastion"),
    ("infernal", 0xFFFF8C1A, "infernal_spirit", "flame_ward"),
    ("umbral", 0xFF2A1838, "umbral_spirit", "kitty_vision"),
]
VIS = [  # (aspect, color, trait, second trait)
    ("aer", 0xFFFFFF7E, "aer_vis", "moonwalker"),
    ("aqua", 0xFF3CD4FC, "aqua_vis", "swift_swim"),
    ("ignis", 0xFFFF5A01, "ignis_vis", "flame_ward"),
    ("ordo", 0xFFD5D4EC, "ordo_vis", "bastion"),
    ("perditio", 0xFF505050, "perditio_vis", "sc:withering"),
    ("terra", 0xFF56C000, "terra_vis", "sturdy"),
    ("vitium", 0xFF800080, "vitium_vis", "cursed"),
]
for _s, _c, _t, _x in SPIRITS:
    P[f"{_s}_spirit"] = (f"{_s.title()} Spirit", _c, ["gem", "advanced"], [f"malum:{_s}_spirit"], "M",
                         {"setting": [f"sc:{_t}", _x], "coating": [f"sc:{_t}", _x]})
for _a, _c, _t, _x in VIS:
    P[f"{_a}_vis_crystal"] = (f"{_a.title()} Vis Crystal", _c, ["gem", "advanced"], [f"thaumaturge:crystal_{_a}"], "M",
                              {"setting": [f"sc:{_t}", _x], "coating": [f"sc:{_t}", _x]})

# 0.36: Born in Chaos, Aquaculture 2, Quark, Supplementaries and Vanilla Backport parts (tools/compat_036.py), built
# with the same stage steps
import compat_036 as _c36  # noqa: E402

assert not set(_c36.P) & set(P), set(_c36.P) & set(P)
P.update(_c36.P)
for _mid, _items in _c36.EXTRA_ITEMS.items():
    P[_mid] = P[_mid][:3] + (P[_mid][3] + _items,) + P[_mid][4:]

# 0.38: the eighteen new mods' parts (tools/compat_038.py)
import compat_038 as _c38  # noqa: E402

assert not set(_c38.P) & set(P), set(_c38.P) & set(P)
P.update(_c38.P)
for _mid, _items in _c38.EXTRA_ITEMS.items():
    P[_mid] = P[_mid][:3] + (P[_mid][3] + _items,) + P[_mid][4:]

# 0.39: the twenty new mods' parts (tools/compat_039.py)
import compat_039 as _c39  # noqa: E402

assert not set(_c39.P) & set(P), set(_c39.P) & set(P)
P.update(_c39.P)
for _mid, _items in _c39.EXTRA_ITEMS.items():
    P[_mid] = P[_mid][:3] + (P[_mid][3] + _items,) + P[_mid][4:]

# material id -> trait id, for the matching-coat armor bonus (SpiritSets.java)
COAT_SETS = {**{f"{s}_spirit": t for s, _, t, _ in SPIRITS}, **{f"{a}_vis_crystal": t for a, _, t, _ in VIS}}

# Tide line bow strings climb by metal
CORD = {"fishing_line": 0.1, "copper_line": 0.12, "iron_line": 0.15, "golden_line": 0.2, "diamond_line": 0.25,
        "twistytwig": 0.1, "blank_thread": 0.15, "algae": 0.1, "resin": 0.1}
FLETCHING = {"wilden_wing": (1.15, 1.1), "blue_crystal_fin": (1.15, 1.25), "bat_wing": (1.05, 1.05), "raven_feather": (1.1, 1.1),
             "brutalfly_wing": (1.2, 1.15), "resplendent_feather": (1.15, 1.25)}
SPIRIT_COAT = (0.15, 1.5, 12)
# rods by stage, like the handles in parts.py (Cuttlebone, Frozen Bone, Blazing Bone, Netherite Rod)
ROD = {"E": (0.05, 0.05, 0.1), "M": (0.15, 0.15, 0.05), "L": (0.25, 0.25, 0.1), "X": (0.35, 0.2, 0.1)}
# a fragment stays under the whole Chaos Shard's coating (0.4, 4.0, 30)
COAT_OVERRIDE = {"chaos_fragment": (0.3, 3.0, 22)}  # a little under a mid-game coating: the trait is the point


def parts(tip, coating, setting, binding, cord, grip, lining, fletching, rod, op):
    out = {}
    for mid, (name, color, cats, items, stage, part_traits) in P.items():
        props = {}
        for part in part_traits:
            if part == "tip":
                props["tip"] = tip(*TIP[stage])
            elif part == "coating":
                props["coating"] = coating(*(SPIRIT_COAT if mid in COAT_SETS else COAT_OVERRIDE.get(mid, COAT[stage])))
            elif part == "setting":
                props["setting"] = setting()
            elif part == "binding":
                props["binding"] = binding(BIND[stage], 2.0 if mid == "esoteric_spool" else 0.0)
            elif part == "cord":
                props["cord"] = cord(CORD.get(mid, 0.25 if stage in "LX" else 0.2))
            elif part == "grip":
                props["grip"] = grip(0.15 if stage == "E" else 0.2, 0.1 if stage == "E" else 0.15)
            elif part == "lining":
                props["lining"] = lining({"E": 0.0, "M": 1.0}.get(stage, 2.0) if mid not in ("maze_slime", "goo")
                                         else 0.0)
                if mid in ("maze_slime", "goo"):
                    props["lining"]["armor_toughness"] = op("ADD", 0.5)
            elif part == "fletching":
                props["fletching"] = fletching(*FLETCHING.get(mid, FLETCH.get(stage, (1.1, 1.1))))
            elif part == "rod":
                props["rod"] = rod(*ROD[stage])
        out[mid] = (name, color, cats, items, props)
    return out


def sets():
    return [(mid, stage, {p: tr for p, tr in pt.items() if tr}) for mid, (_, _, _, _, stage, pt) in P.items()]


# main materials added in group5.py: their trait lists (stage from their harvest tier)
MAIN_SETS = [
    ("rogdorium", {"main": ["sturdy", "malleable", "hard", "bastion"]}),
    ("relic_gold", {"main": ["gold_digger", "brilliant", "ancient", "lucky"]}),
    ("hop_graphite", {"main": ["light", "flexible", "accelerate", "sturdy"]}),
    ("blazing_quartz", {"main": ["fiery", "lustrous", "heat_resistant"], "setting": ["sc:fiery_forge", "mighty"]}),
    ("refined_soulstone", {"main": ["lustrous", "sc:weakening", "holy"], "setting": ["sc:soul_ward_halo", "bastion"]}),
    ("raw_brilliance", {"main": ["lucky", "brilliant", "sc:experience_mend"]}),
    ("quicksilver", {"main": ["accelerate", "light", "lustrous", "flexible"], "setting": ["sc:swiftness", "reach"]}),
    ("resonating_gem", {"main": ["stellar", "refractive", "lustrous", "lucky"], "setting": ["sc:starlit", "sc:farsight"]}),
    ("soul_shard", {"main": ["sc:soulbound", "sc:weakening", "cursed", "jagged"], "setting": ["cursed", "mighty"]}),
    ("bismuth_crystal", {"main": ["refractive", "lustrous", "crushing", "brilliant"], "setting": ["lucky", "sc:gilded"]}),
    ("luminous_crystal", {"main": ["lustrous", "lucky", "sc:experience_mend", "sc:champion_bane"]}),
    ("uraninite", {"main": ["accelerate", "jagged", "sc:radiation_shield", "hard"], "setting": ["magnetic", "mighty"]}),
] + _c36.MAIN_SETS + _c38.MAIN_SETS + _c39.MAIN_SETS
