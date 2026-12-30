"""Alloy set bonuses and trait combos: writes BonusData.java (the Java side runs them, bonus/BonusEngine.java) and the
tooltip text. Run after alloys.py and traits.py:  python3 tools/bonuses.py

Set bonuses. Wearing a full set (all four armor pieces) whose main material is the same Crossroads alloy gives that
alloy's set bonus. It is put together from halves: every metal that goes into an alloy brings one half (METAL_HALF),
themed on what the metal is known for, so Hellforged Steel (Fiery + Ignitium) burns attackers and Spirit Steel
(Soul Stained Steel + Dark Steel) soaks a hit and hardens you. A half's level is the alloy's stage (iron tier and
below 1, diamond 2, netherite 3, past netherite 4); two metals with the same half merge into one, a level higher
(at most 5). Set bonuses are not traits: they never take one of an alloy's trait slots.

Trait combos. Two traits on one piece of gear (from any of its parts: head, rod, tip, coating, grip...) unlock a third
effect, a combo, that no material carries. Weapon combos work while the gear is in your main hand; armor combos work
for every piece that has them, a quarter of the full effect per piece. Combos are not traits either, so they don't
count toward any trait budget.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from alloy_defs import ALLOYS  # noqa: E402

ROOT = os.path.join(HERE, "..", "src", "main", "resources")
NS = "silentcrossroads"
MATS = os.path.join(ROOT, f"data/{NS}/silentgear_materials")
JAVA = os.path.join(HERE, "..", "src", "main", "java", "io", "github", "rickygamer28", "silentcrossroads", "bonus",
                    "BonusData.java")
ROMAN = ["", "I", "II", "III", "IV", "V"]


def B(kind, value=0.0, chance=0.0, seconds=0, effect="", amp=0, filter=""):
    """One effect the Java side runs (bonus/Bonus.java has what each kind does with these numbers)."""
    return dict(kind=kind, value=value, chance=chance, seconds=seconds, effect=effect, amp=amp, filter=filter)


def pct(x):
    return f"{round(x * 100)}%"


# ---------------------------------------------------------------- the halves: (name, level -> (effects, description))
def _ember(L):
    return [B("IGNITE_ATTACKER", seconds=2 + L)], f"Attackers burn for {2 + L} s"


def _frost(L):
    a = min(L - 1, 2)
    return [B("ATTACKER_EFFECT", chance=1, seconds=3, effect="minecraft:slowness", amp=a)], \
        f"Attackers get Slowness {ROMAN[a + 1]} for 3 s"


def _soul(L):
    v = min(0.9, 0.4 + 0.1 * L)
    return [B("SOAK", value=v, seconds=30)], f"Once every 30 s, a hit on you is cut by {pct(v)}"


def _void(L):
    a = 1 if L >= 3 else 0
    return [B("ATTACKER_EFFECT", chance=1, seconds=3, effect="minecraft:wither", amp=a)], \
        f"Attackers get Wither {ROMAN[a + 1]} for 3 s"


def _holy(L):
    a = 1 if L >= 4 else 0
    return [B("POTION", effect="minecraft:regeneration", amp=a, filter="low_health"),
            B("DAMAGE", value=0.05 * L, filter="undead")], \
        f"Regeneration {ROMAN[a + 1]} below half health; +{pct(0.05 * L)} damage to undead"


def _storm(L):
    c = 0.05 * L
    return [B("LIGHTNING", chance=c, seconds=8)], f"{pct(c)} chance to strike attackers with lightning (8 s cooldown)"


def _energy(L):
    a = 1 if L >= 3 else 0
    return [B("POTION", effect="minecraft:speed", amp=a)], f"Speed {ROMAN[a + 1]}"


def _arcane(L):
    v = min(0.6, 0.1 * L)
    return [B("REDUCE", value=v, filter="magic")], f"{pct(v)} less magic damage"


def _verdant(L):
    s = max(2, 8 - L)
    return [B("REPAIR", value=1, seconds=s)], f"Each piece repairs 1 durability every {s} s"


def _sky(L):
    v = min(1.0, 0.25 * L)
    return [B("REDUCE", value=v, filter="fall")], f"{pct(v)} less fall damage"


def _star(L):
    out, text = [B("POTION", effect="minecraft:night_vision")], "Night Vision"
    if L >= 2:
        out.append(B("POTION", effect="minecraft:luck", amp=L - 2))
        text += f" and Luck {ROMAN[L - 1]}"
    return out, text


def _time(L):
    c = 0.04 * L
    return [B("DODGE", chance=c)], f"{pct(c)} chance to dodge a hit"


def _fortune(L):
    a = L - 1
    return [B("POTION", effect="minecraft:luck", amp=a)], f"Luck {ROMAN[a + 1]}"


def _dragon(L):
    v = min(0.75, 0.15 * L)
    return [B("REDUCE", value=v, filter="fire"), B("REDUCE", value=v, filter="explosion")], \
        f"{pct(v)} less fire and explosion damage"


def _bulwark(L):
    v = 0.03 * L
    return [B("REDUCE", value=v)], f"{pct(v)} less damage from everything"


def _chaos(L):
    c = min(0.5, 0.1 * L)
    return [B("RANDOM_ATTACKER_EFFECT", chance=c, seconds=4)], \
        f"{pct(c)} chance to give attackers a random bad effect for 4 s"


def _matter(L):
    v = 0.1 * L
    return [B("REFLECT", value=v)], f"Reflects {pct(v)} of the damage you take back at the attacker"


def _blood(L):
    v = 0.03 * L
    return [B("LIFESTEAL", value=v)], f"Your melee hits heal you for {pct(v)} of their damage"


def _ender(L):
    c = min(0.6, 0.15 * L)
    return [B("DODGE", chance=c, filter="projectile")], f"{pct(c)} chance for projectiles to pass through you"


def _shadow(L):
    v = 0.08 * L
    return [B("DAMAGE", value=v, filter="night")], f"+{pct(v)} damage at night"


def _tech(L):
    a = 1 if L >= 3 else 0
    return [B("POTION", effect="minecraft:haste", amp=a)], f"Haste {ROMAN[a + 1]}"


def _bounce(L):
    a = 1 if L >= 3 else 0
    v = min(1.0, 0.15 * L)
    return [B("POTION", effect="minecraft:jump_boost", amp=a), B("REDUCE", value=v, filter="fall")], \
        f"Jump Boost {ROMAN[a + 1]}; {pct(v)} less fall damage"


def _warborn(L):
    v = 0.05 * L
    return [B("DAMAGE", value=v)], f"+{pct(v)} damage dealt"


def _promethean(L):
    v, d = min(1.0, 0.2 * L), 0.04 * L
    return [B("REDUCE", value=v, filter="fire"), B("DAMAGE", value=d)], f"{pct(v)} less fire damage; +{pct(d)} damage dealt"


HALVES = {
    "ember": ("Ember", _ember), "frost": ("Frost", _frost), "soul": ("Soulguard", _soul), "void": ("Void", _void),
    "holy": ("Hallowed", _holy), "storm": ("Storm", _storm), "energy": ("Charged", _energy),
    "arcane": ("Arcane", _arcane), "verdant": ("Verdant", _verdant), "sky": ("Skyborne", _sky),
    "star": ("Starlit", _star), "time": ("Chrono", _time), "fortune": ("Fortune", _fortune),
    "dragon": ("Dragonhide", _dragon), "bulwark": ("Bulwark", _bulwark), "chaos": ("Chaos", _chaos),
    "matter": ("Dense Matter", _matter), "blood": ("Bloodthirst", _blood), "ender": ("Ender", _ender),
    "shadow": ("Nightstalker", _shadow), "tech": ("Overclock", _tech), "bounce": ("Bounce", _bounce),
    "warborn": ("Warborn", _warborn), "promethean": ("Promethean", _promethean),
}

# every metal that goes into a Crossroads alloy, and the half it brings
METAL_HALF = {
    # Silent Gear's own metals in 0.37 alloys
    "brass": "tech", "osmium": "bulwark", "electrum": "energy", "refined_obsidian": "bulwark",
    "refined_glowstone": "star", "ironwood_ingot": "verdant",
    # fire
    "fiery_ingot": "ember", "dawnstone": "ember", "pyrium": "ember", "blazegold": "ember", "blazing_crystal": "ember",
    "ignitium": "ember", "nichrome": "ember", "dragonsteel_fire": "ember", "gobber_nether": "ember",
    # ice
    "dragonsteel_ice": "frost", "froststeel": "frost",
    # souls and spirits
    "soul_stained_steel": "soul", "soularium": "soul", "spirit_attuned_gem": "soul",
    # void
    "void_metal": "void", "charged_void_metal": "void", "arcanus_dark_matter": "void",
    # holy and divine
    "hallowed_gold": "holy", "arcane_silver": "holy", "elementium": "holy", "ichorium": "holy",
    # lightning and explosions
    "dragonsteel_lightning": "storm", "charged_certus_quartz": "storm", "nitro_crystal": "storm",
    # energy
    "energized_steel": "energy", "fluxite": "energy", "pulsating_crystal": "energy", "energite": "energy",
    "spirited_crystal": "energy", "vibrant_alloy": "energy", "empowered_restonia_crystal": "energy",
    # magic
    "thaumium": "arcane", "mithril": "arcane", "source_gem": "arcane", "mithrillium": "arcane",
    "arcane_gold": "arcane", "salis": "arcane", "arcane_ingot": "arcane", "mana_diamond": "arcane",
    "arcane_crystal": "arcane", "mithminite": "arcane",
    # nature
    "manasteel": "verdant", "terrasteel": "verdant", "prudentium": "verdant", "gaia": "verdant",
    "steeleaf_ingot": "verdant",
    # sky
    "gravitite": "sky", "zanite": "sky", "celestigem": "sky",
    # stars
    "starmetal": "star", "moonstone_shard": "star", "rock_crystal": "star", "celestial_crystal": "star",
    "dream_metal": "star", "infinity": "star",
    # time
    "ancient_metal": "time", "zeiton": "time", "artronic_gold": "time", "time_crystal": "time",
    "zeiton_steel": "time", "forgotten_metal": "time", "amber": "time", "prescient_crystal": "time",
    # wealth
    "deorum": "fortune", "prosperity": "fortune", "cthonic_gold": "fortune", "perfect_buddysteel": "fortune",
    "empowered_emeradic_crystal": "fortune",
    # dragons
    "awakened_draconium": "dragon", "draconium": "dragon", "red_geode": "dragon",
    # sturdy metals
    "steel": "bulwark", "knightly_ingot": "bulwark", "dark_steel": "bulwark", "allthemodium": "bulwark", "wrought_iron": "bulwark",
    "bedrockium": "bulwark", "ferricore": "bulwark", "andesite_alloy": "bulwark", "obsidiansteel": "bulwark",
    "duratium": "bulwark", "dwarven_mithril": "bulwark",
    # chaos
    "randomium": "chaos", "primordial_pearl": "chaos", "chaos_heart": "chaos", "cinnabar": "chaos",
    # matter
    "red_matter": "matter", "dark_matter": "matter", "ianthium": "matter", "dwarf_star_alloy": "matter",
    "neutronium": "matter", "violet_matter": "matter", "unobtainium": "matter",
    # blood and curses
    "cursium": "blood", "malignant_pewter": "blood", "demon_metal": "blood",
    # the End
    "iesnium": "ender", "gobber_end": "ender", "purple_geode": "ender", "end_steel": "ender", "enderite": "ender",
    # shadow
    "eclipse_alloy": "shadow", "ghost_ingot": "shadow", "black_quartz": "shadow", "dark_gem": "shadow",
    "shadow_gem": "shadow", "utherium": "shadow",
    # machines
    "fluix": "tech", "chrome": "tech", "certus_quartz": "tech", "quartz_enriched_copper": "tech",
    "iridium": "tech", "quartz_enriched_iron": "tech",
    # slime
    "pink_slime": "bounce",
    # raw power
    "vibranium": "warborn", "insanium": "warborn", "crystal_matrix": "warborn", "supremium": "warborn",
    "imperium": "warborn", "unobtainium_vibranium_alloy": "warborn", "awakened_supremium": "warborn",
}

# Metal sets. A full armor set whose plates are one hard-to-get mod metal or gem (difficulty 3 or more in
# tools/metal_difficulty.py) gives that material's half on its own, at a level from its difficulty:
#   3 -> II, 3.5 to 4 -> III, 4.5 to 5 -> IV   (an alloy has two or more halves, so alloys stay the better sets)
# Materials that already carry a set trait of their own (set_draconic, set_red_matter...) are left out.
METAL_SET_MIN = 3.0
SET_THEME = {
    **METAL_HALF,
    "yellow_matter": "matter", "white_matter": "matter", "purple_matter": "matter", "pink_matter": "matter",
    "orange_matter": "matter", "magenta_matter": "matter", "lime_matter": "matter", "green_matter": "matter",
    "fading_matter": "matter", "cyan_matter": "matter", "blue_matter": "matter",
    "prometheum": "promethean", "adaminite": "bulwark", "true_perfect_buddysteel": "fortune",
    "unobtainium_allthemodium_alloy": "bulwark", "vibranium_allthemodium_alloy": "bulwark",
    "evil_infused_iron": "shadow", "rifting": "ender", "fibric": "chaos", "crimson_alloy": "blood",
    "crimson_metal": "blood", "rogdorium": "bulwark", "gronckle_iron": "dragon", "belzium": "dragon", "sapphire": "frost", "crimson_gem": "blood", "black_steel": "frost",
    # gems
    "relic_gold": "holy", "bismuth_crystal": "chaos",
    "carminite": "ember", "dragonstone": "dragon", "paltaeria": "sky", "resonating_gem": "star",
    "vibrant_crystal": "energy", "ender_crystal": "ender", "empowered_diamatine_crystal": "bulwark",
    "weather_crystal": "storm",
}

import compat_038 as _c38  # noqa: E402  (0.38: the eighteen new mods)
SET_THEME.update(_c38.SET_THEME)
import compat_039 as _c39  # noqa: E402  (0.39: the twenty new mods)
SET_THEME.update(_c39.SET_THEME)


def metal_level(d):
    return max(1, min(4, int(d + 0.5) - 1))


def metal_sets():
    """(material id, difficulty, half, level) for every hard metal or gem that gets a set of its own."""
    import metal_difficulty as md
    out = []
    for mid in list(md.METALS) + list(md.GEMS):
        d = md.difficulty(mid)
        path = os.path.join(MATS, f"{mid}.json")
        if d is None or d < METAL_SET_MIN or not os.path.exists(path):
            continue
        main = json.load(open(path))["properties"].get("silentgear:main", {})
        if not main.get("armor"):
            continue  # no armor made of it
        traits = [t["trait"] for t in main.get("traits", [])]
        if any(t.split(":")[-1].startswith("set_") for t in traits):
            continue
        half = SET_THEME.get(mid)
        if half is None:
            raise SystemExit(f"bonuses.py: {mid} (difficulty {d}) has no theme in SET_THEME")
        out.append((mid, d, half, metal_level(d)))
    return out


# ---------------------------------------------------------------- trait combos
# (id, name, trait a, trait b, worn, effects, description). Trait ids without a namespace are Silent Gear's.
COMBOS = [
    # weapons and tools, in the main hand
    ("thermal_shock", "Thermal Shock", "fiery", "chilled", False,
     [B("DAMAGE", value=0.25, filter="burning"), B("TARGET_EFFECT", chance=1, seconds=3, effect="minecraft:slowness", amp=1)],
     "+25% damage to burning targets, and hits slow them"),
    ("holy_fire", "Holy Fire", "holy", "fiery", False, [B("DAMAGE", value=0.2, filter="undead")],
     "+20% damage to undead"),
    ("shatter", "Shatter", "crushing", "jagged", False,
     [B("TARGET_EFFECT", chance=1, seconds=4, effect="minecraft:weakness", amp=0)], "Hits weaken the target"),
    ("lucky_edge", "Lucky Edge", "lucky", "sharp", False, [B("CRIT", value=1.0, chance=0.1)],
     "10% chance for a hit to deal double damage"),
    ("rot", "Rot", f"{NS}:withering", "cursed", False,
     [B("TARGET_EFFECT", chance=1, seconds=4, effect="minecraft:wither", amp=1)], "Hits give Wither II"),
    ("overdrive", "Overdrive", "accelerate", "light", False, [B("POTION", effect="minecraft:haste", amp=0)],
     "Haste while held"),
    ("starfall", "Starfall", "stellar", "moonwalker", False, [B("DAMAGE", value=0.2, filter="night")],
     "+20% damage at night"),
    ("viper", "Viper", "venom", "jagged", False,
     [B("TARGET_EFFECT", chance=1, seconds=6, effect="minecraft:poison", amp=1)], "Hits give Poison II"),
    ("bloodlust", "Bloodlust", "mighty", "jagged", False, [B("LIFESTEAL", value=0.05)],
     "Hits heal you for 5% of their damage"),
    ("heavy_blow", "Heavy Blow", "mighty", "crushing", False, [B("DAMAGE", value=0.15, filter="full_health")],
     "+15% damage to targets at full health"),
    # armor, per piece
    ("molten_shell", "Molten Shell", "fiery", "flame_ward", True, [B("IGNITE_ATTACKER", seconds=4)],
     "Attackers burn (4 s with four pieces)"),
    ("hoarfrost", "Hoarfrost", "chilled", "snow_walker", True,
     [B("ATTACKER_EFFECT", chance=1, seconds=3, effect="minecraft:slowness", amp=0)], "Attackers are slowed"),
    ("fortress", "Fortress", "adamant", "bastion", True, [B("REDUCE", value=0.12)],
     "Up to 12% less damage from everything"),
    ("living_metal", "Living Metal", "renew", "organic", True, [B("REPAIR", value=1, seconds=4)],
     "Repairs 1 durability every 4 s"),
    ("starsight", "Starsight", "stellar", "kitty_vision", True, [B("POTION", effect="minecraft:night_vision")],
     "Night Vision (with two or more pieces)"),
    ("sanctuary", "Sanctuary", "holy", "brilliant", True,
     [B("POTION", effect="minecraft:regeneration", amp=0, filter="low_health")],
     "Regeneration below half health (with two or more pieces)"),
    ("prism_ward", "Prism Ward", "refractive", "lustrous", True, [B("REFLECT", value=0.2)],
     "Reflects up to 20% of the damage you take"),
    ("null_field", "Null Field", "void_ward", "refractive", True, [B("REDUCE", value=0.3, filter="magic")],
     "Up to 30% less magic damage"),
    # for the late metals and gems (the traits they share)
    ("juggernaut", "Juggernaut", "hard", "mighty", False, [B("CRIT", value=0.5, chance=0.15)],
     "15% chance for a hit to deal +50% damage"),
    ("soul_reaper", "Soul Reaper", "cursed", "renew", False, [B("LIFESTEAL", value=0.06)],
     "Hits heal you for 6% of their damage"),
    ("wildfire", "Wildfire", "fiery", "accelerate", False,
     [B("DAMAGE", value=0.15, filter="burning"), B("POTION", effect="minecraft:haste", amp=0)],
     "+15% damage to burning targets; Haste while held"),
    ("void_edge", "Void Edge", "jagged", "void_ward", False,
     [B("TARGET_EFFECT", chance=1, seconds=4, effect="minecraft:weakness", amp=1)], "Hits give Weakness II"),
    ("hexblade", "Hexblade", "cursed", "sharp", False, [B("DAMAGE", value=0.2, filter="full_health")],
     "+20% damage to targets at full health"),
    ("titan", "Titan", "hard", "sturdy", True, [B("REDUCE", value=0.1), B("REDUCE", value=0.3, filter="explosion")],
     "Up to 10% less damage, and up to 30% less from explosions"),
    ("phoenix", "Phoenix", "renew", "flame_ward", True, [B("REDUCE", value=0.5, filter="fire")],
     "Up to 50% less fire damage"),
    ("undying", "Undying", "renew", "mighty", True, [B("SOAK", value=0.6, seconds=40)],
     "Once every 40 s, a hit on you is cut by up to 60%"),
    ("event_horizon", "Event Horizon", "void_ward", "renew", True, [B("DODGE", chance=0.25, filter="projectile")],
     "Up to 25% chance for projectiles to pass through you"),
    ("bedrock", "Bedrock", "heavy", "bastion", True, [B("REDUCE", value=0.12)],
     "Up to 12% less damage from everything"),
    ("swiftstep", "Swiftstep", "light", "flexible", True, [B("POTION", effect="minecraft:speed", amp=0)],
     "Speed (with two or more pieces)"),
]

# ---------------------------------------------------------------- building


# Full armor sets whose four coatings are the same Malum spirit or Thaumaturge primal crystal (tools/compat_035.py):
# coating material id -> (effects, tooltip text). Worked out like the alloy set bonuses (BonusEngine).
COAT_SETS = {
    "sacred_spirit": ([B("POTION", effect="minecraft:regeneration", filter="low_health"), B("DAMAGE", value=0.1, filter="undead")],
                      "Regeneration at low health; +10% damage to undead"),
    "wicked_spirit": ([B("ATTACKER_EFFECT", chance=1, seconds=3, effect="minecraft:weakness"), B("LIFESTEAL", value=0.05)],
                      "Attackers are weakened; hits heal you for 5% of their damage"),
    "arcane_spirit": ([B("REDUCE", value=0.1, filter="magic"), B("POTION", effect="minecraft:luck")],
                      "-10% magic damage; Luck"),
    "eldritch_spirit": ([B("DAMAGE", value=0.08), B("CRIT", value=0.5, chance=0.1)],
                        "+8% damage; 10% chance of +50% damage"),
    "aqueous_spirit": ([B("POTION", effect="minecraft:water_breathing", filter="in_water"),
                        B("POTION", effect="minecraft:dolphins_grace", filter="in_water")],
                       "Water Breathing and Dolphin's Grace in water"),
    "aerial_spirit": ([B("POTION", effect="minecraft:speed"), B("REDUCE", value=0.5, filter="fall")],
                      "Speed; -50% fall damage"),
    "earthen_spirit": ([B("REDUCE", value=0.08), B("REDUCE", value=0.3, filter="explosion")],
                       "-8% damage taken; -30% explosion damage"),
    "infernal_spirit": ([B("POTION", effect="minecraft:fire_resistance"), B("IGNITE_ATTACKER", seconds=4)],
                        "Fire Resistance; attackers catch fire"),
    "umbral_spirit": ([B("POTION", effect="minecraft:night_vision"), B("DODGE", chance=0.08)],
                      "Night Vision; 8% chance to dodge a hit"),
    "aer_vis_crystal": ([B("POTION", effect="minecraft:jump_boost"), B("REDUCE", value=0.5, filter="fall")],
                        "Jump Boost; -50% fall damage"),
    "aqua_vis_crystal": ([B("POTION", effect="minecraft:conduit_power", filter="in_water")],
                         "Conduit Power in water"),
    "ignis_vis_crystal": ([B("REDUCE", value=0.3, filter="fire"), B("IGNITE_ATTACKER", seconds=4)],
                          "-30% fire damage; attackers catch fire"),
    "ordo_vis_crystal": ([B("REDUCE", value=0.1), B("SOAK", value=0.5, seconds=30)],
                         "-10% damage taken; once every 30 s a hit is halved"),
    "perditio_vis_crystal": ([B("ATTACKER_EFFECT", chance=1, seconds=3, effect="minecraft:wither"), B("DAMAGE", value=0.05)],
                             "Attackers wither; +5% damage"),
    "terra_vis_crystal": ([B("REDUCE", value=0.06), B("REPAIR", value=1, seconds=10)],
                          "-6% damage taken; each piece repairs 1 durability every 10 s"),
    "vitium_vis_crystal": ([B("DAMAGE", value=0.15), B("RANDOM_ATTACKER_EFFECT", chance=0.2, seconds=4),
                            B("POTION", effect="minecraft:unluck")],
                           "+15% damage; attackers may get a random harmful effect; Bad Luck"),
}


def tier_level(alloy_id):
    main = json.load(open(os.path.join(MATS, f"{alloy_id}.json")))["properties"]["silentgear:main"]
    hint = int(main["harvest_tier"]["level_hint"])
    return 1 if hint <= 2 else 2 if hint == 3 else 3 if hint == 4 else 4


def set_for(alloy):
    base = tier_level(alloy.id)
    counts = {}
    for parent in alloy.parents:
        half = METAL_HALF.get(parent)
        if half is None:
            raise SystemExit(f"bonuses.py: metal {parent} (in {alloy.id}) has no set bonus half in METAL_HALF")
        counts[half] = counts.get(half, 0) + 1
    halves = [(h, min(5, base + n - 1)) for h, n in counts.items()]
    effects = []
    for h, lvl in halves:
        effects += HALVES[h][1](lvl)[0]
    return halves, effects


def java_bonus(b):
    return (f'new Bonus(Bonus.Kind.{b["kind"]}, {float(b["value"])}f, {float(b["chance"])}f, {int(b["seconds"])}, '
            f'"{b["effect"]}", {int(b["amp"])}, "{b["filter"]}")')


def trait_id(t):
    return t if ":" in t else f"silentgear:{t}"


def main():
    lang_path = os.path.join(ROOT, f"assets/{NS}/lang/en_us.json")
    lang = json.load(open(lang_path))
    for key in [k for k in lang if k.startswith(f"set.{NS}.") or k.startswith(f"combo.{NS}.") or k.startswith(f"coat.{NS}.")]:
        del lang[key]
    lang[f"set.{NS}.title"] = "Set bonus: %s Plate (%s/4)"
    lang[f"set.{NS}.half"] = "%s %s: %s"
    lang[f"combo.{NS}.line"] = "Combo: %s"
    lang[f"combo.{NS}.desc"] = "%s (%s + %s)"
    used_levels = set()
    sets = []
    for a in ALLOYS:
        halves, effects = set_for(a)
        used_levels |= set(halves)
        sets.append((a.id, halves, effects))
    msets = metal_sets()
    for mid, d, h, lvl in msets:
        sets.append((mid, [(h, lvl)], HALVES[h][1](lvl)[0]))
    for h, (name, fn) in HALVES.items():
        lang[f"set.{NS}.half.{h}"] = name
        for lvl in range(1, 6):
            lang[f"set.{NS}.half.{h}.{lvl}"] = fn(lvl)[1]
    lang[f"coat.{NS}.title"] = "Coating set: %s (%s/4)"
    for mid, (effects, desc) in COAT_SETS.items():
        lang[f"coat.{NS}.{mid}"] = desc
    for cid, name, a, b, worn, effects, desc in COMBOS:
        lang[f"combo.{NS}.{cid}"] = name
        lang[f"combo.{NS}.{cid}.desc"] = desc
    with open(lang_path, "w") as f:
        json.dump(lang, f, indent=2, sort_keys=True)
        f.write("\n")

    set_rows = ",\n".join(
        f'            Map.entry("{aid}", new SetBonus(List.of('
        + ", ".join(f'new Half("{h}", {lvl})' for h, lvl in halves) + "),\n                    List.of("
        + ", ".join(java_bonus(b) for b in effects) + ")))"
        for aid, halves, effects in sets)
    combo_rows = ",\n".join(
        f'            new Combo("{cid}", ResourceLocation.parse("{trait_id(a)}"), ResourceLocation.parse("{trait_id(b)}"), '
        f'{"true" if worn else "false"},\n                    List.of(' + ", ".join(java_bonus(x) for x in effects) + "))"
        for cid, name, a, b, worn, effects, desc in COMBOS)
    coat_rows = ",\n".join(
        f'            Map.entry("{mid}", List.of(' + ", ".join(java_bonus(x) for x in effects) + "))"
        for mid, (effects, desc) in COAT_SETS.items())
    os.makedirs(os.path.dirname(JAVA), exist_ok=True)
    with open(JAVA, "w") as f:
        f.write(f"""package io.github.rickygamer28.silentcrossroads.bonus;

import net.minecraft.resources.ResourceLocation;

import java.util.List;
import java.util.Map;

/** Generated by tools/bonuses.py. Do not edit by hand: change the script and run it. */
public final class BonusData {{
    private BonusData() {{}}

    /** One half of a set bonus, brought by one of the alloy's metals (two metals with the same half: one level up). */
    public record Half(String id, int level) {{}}

    /** A Crossroads alloy's full-set bonus: the halves (for the tooltip) and what they do together. */
    public record SetBonus(List<Half> halves, List<Bonus> bonuses) {{}}

    /** Two traits on one piece of gear that unlock a combo. worn: armor (a quarter per piece); otherwise main hand. */
    public record Combo(String id, ResourceLocation traitA, ResourceLocation traitB, boolean worn, List<Bonus> bonuses) {{}}

    /**
     * By material id (silentcrossroads:&lt;id&gt;): every Crossroads alloy, and the hard-to-get mod metals and gems that
     * have a set of their own (one half).
     */
    public static final Map<String, SetBonus> SETS = Map.ofEntries(
{set_rows});

    public static final List<Combo> COMBOS = List.of(
{combo_rows});

    /** Four armor pieces coated with the same material (a Malum spirit or a Thaumaturge primal crystal), by id. */
    public static final Map<String, List<Bonus>> COAT_SETS = Map.ofEntries(
{coat_rows});
}}
""")
    halves_used = sorted({h for _, hs, _ in sets for h, _ in hs})
    json.dump([dict(id=mid, difficulty=d, half=h, level=lvl) for mid, d, h, lvl in msets],
              open(os.path.join(HERE, "metal_sets.json"), "w"), indent=1)
    print(f"{len(msets)} metal and gem sets")
    print(f"{len(sets)} set bonuses from {len(halves_used)} halves, {len(COMBOS)} combos, {len(COAT_SETS)} coating sets")


if __name__ == "__main__":
    main()
