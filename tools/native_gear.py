"""The real tool numbers of each material's own gear in its mod, and how they convert to Silent Gear's scale.

NATIVE: material -> (durability, mining speed, attack bonus, source), read from each mod's own tool tier in its
jar (2026-12, the test pack's versions). Endgame materials are not here: they are set by add_metals.ENDGAME, which
already uses their mods' numbers as they are.

Conversion (to_silent_gear): Silent Gear's own metals are stronger than vanilla's from the netherite tier on (its
netherite-tier band runs 2000-3700 durability, Tyrian Steel 3652 / 8 / 18, while vanilla netherite is 2031 / 9 / 4).
So a mod's numbers are scaled by how that tier's vanilla gear maps onto Silent Gear: each stat is multiplied by
(Silent Gear reference / vanilla reference) for the material's harvest tier. Vanilla iron and diamond match Silent
Gear's own iron and diamond exactly; vanilla netherite maps to the middle of Silent Gear's netherite tier. The result
is kept within 5% of the tier's band, so nothing skips a tier; how far a mod's gear sits outside the band is reported.
"""

# vanilla reference gear per Silent Gear band: (durability, speed, attack)
VANILLA = {
    "stone": (131, 4.0, 1.0),
    "iron": (250, 6.0, 2.0),
    "diamond": (1561, 8.0, 3.0),
    "netherite": (2031, 9.0, 4.0),
}
# where that vanilla gear sits on Silent Gear's scale (iron and diamond: Silent Gear's own iron and diamond;
# netherite: the middle of the netherite band)
SILENT_GEAR = {
    "stone": (140, 4.0, 1.0),
    "iron": (250, 6.0, 2.0),
    "diamond": (1561, 8.0, 3.0),
    "netherite": (2850, 15.5, 7.25),
}

NATIVE = {
    # Botania
    "manasteel": (300, 6.2, 2.0, "Botania manasteel tools"),
    "elementium": (720, 6.2, 2.0, "Botania elementium tools"),
    "terrasteel": (2300, 9.0, 4.0, "Botania terrasteel tools"),
    # Twilight Forest
    "ironwood_ingot": (512, 6.5, 2.0, "Twilight Forest ironwood tools"),
    "fiery_ingot": (1024, 9.0, 4.0, "Twilight Forest fiery tools"),
    "steeleaf_ingot": (131, 8.0, 3.0, "Twilight Forest steeleaf tools"),
    "knightly_ingot": (512, 8.0, 3.0, "Twilight Forest knightmetal tools"),
    # The Undergarden
    "cloggrum": (286, 6.0, 3.0, "Undergarden cloggrum tools"),
    "froststeel": (575, 7.0, 2.0, "Undergarden froststeel tools"),
    "utherium": (1279, 8.5, 3.5, "Undergarden utherium tools"),
    "forgotten_metal": (1876, 8.0, 3.0, "Undergarden forgotten tools"),
    # The Aether
    "zanite": (250, 6.0, 2.0, "Aether zanite tools"),
    "gravitite": (1561, 8.0, 3.0, "Aether gravitite tools"),
    # Malum, Occultism
    "soul_stained_steel": (1250, 7.5, 2.5, "Malum soul stained steel tools"),
    "malignant_pewter": (2500, 8.0, 4.0, "Malum malignant alloy tools"),
    "iesnium": (1561, 10.0, 4.0, "Occultism iesnium tools"),
    # Just Dire Things
    "ferricore": (500, 7.0, 2.5, "Just Dire Things ferricore tools"),
    "blazegold": (1440, 12.0, 3.0, "Just Dire Things blazegold tools"),
    "celestigem": (1561, 10.0, 4.0, "Just Dire Things celestigem tools"),
    "eclipse_alloy": (2561, 16.0, 5.0, "Just Dire Things eclipse alloy tools"),
    # Buddycards
    "buddysteel": (2048, 8.0, 2.5, "Buddycards buddysteel tools"),
    "charged_buddysteel": (2560, 9.0, 3.5, "Buddycards charged buddysteel tools"),
    "perfect_buddysteel": (4096, 10.0, 5.0, "Buddycards perfect buddysteel tools"),
    "true_perfect_buddysteel": (6144, 11.0, 5.5, "Buddycards true perfect buddysteel tools"),
    # L_Ender's Cataclysm
    "ancient_metal": (750, 8.0, 2.0, "Cataclysm ancient metal tools"),
    "black_steel": (750, 8.0, 2.0, "Cataclysm black steel tools"),
    # Mystical Agriculture (supremium and up are endgame)
    "inferium": (2000, 9.0, 4.0, "Mystical Agriculture inferium tools"),
    "prudentium": (2800, 11.0, 6.0, "Mystical Agriculture prudentium tools"),
    "tertium": (4000, 14.0, 9.0, "Mystical Agriculture tertium tools"),
    "imperium": (6000, 19.0, 13.0, "Mystical Agriculture imperium tools"),
    "soulium": (400, 5.0, 3.0, "Mystical Agriculture soulium tools"),
    # Embers, Ender IO, Book of Dragons
    "dawnstone": (644, 7.5, 2.5, "Embers dawnstone tools"),
    "dark_steel": (2000, 8.0, 3.0, "Ender IO dark steel tools"),
    "gronckle_iron": (1561, 12.0, 2.0, "gronckle iron tools (Dragons of Berk's numbers; Book of Dragons has no tools)"),
    # Thaumaturge (void tools repair themselves, hence their low durability)
    "thaumium": (500, 7.0, 2.5, "Thaumaturge thaumium tools"),
    "void_metal": (150, 8.0, 3.0, "Thaumaturge void metal tools (self-repairing)"),
    # Ice and Fire (dragonsteel is endgame)
    "ghost_ingot": (3000, 10.0, 5.0, "Ice and Fire ghost sword"),
    # Wyrmroost
    "blue_geode": (1732, 7.5, 0.5, "Wyrmroost blue geode tools"),
    "red_geode": (2031, 8.5, 0.5, "Wyrmroost red geode tools"),
    "purple_geode": (4214, 10.0, 0.0, "Wyrmroost purple geode tools"),
    # Gobber (config defaults)
    "gobber": (3800, 9.0, 9.0, "Gobber tools (config default)"),
    "gobber_nether": (5200, 12.0, 9.0, "Nether Gobber tools (config default)"),
    "gobber_end": (8000, 14.0, 9.0, "End Gobber tools (config default)"),
    # Applied Energistics 2 (certus = iron tools; fluix = iron with 3x durability and 1.2x speed)
    "certus_quartz": (250, 6.0, 2.0, "AE2 certus quartz tools"),
    "fluix": (750, 7.2, 2.0, "AE2 fluix tools"),
    # Draconic Evolution (energy tools: no durability of their own; draconium tier speed 10, 7.9 sword damage)
    "draconium": (None, 10.0, 3.9, "Draconic Evolution draconium tools"),
}

BAND_SLACK = 0.05


def band_of(tier_name, band_of_tier=None):
    if band_of_tier is None:
        import add_metals
        band_of_tier = add_metals.BAND_OF_TIER
    return band_of_tier.get(tier_name)


def to_silent_gear(mid, tier_name, band_of_tier=None, ladder=None):
    """Converts material mid's own gear to Silent Gear's scale for its harvest tier.

    Returns ({"dur", "speed", "atk"} targets before the band limit, the same after it, band) or None."""
    if ladder is None:
        import add_metals
        ladder = add_metals.LADDER
    if mid not in NATIVE:
        return None
    band = band_of(tier_name, band_of_tier)
    if band is None:
        return None
    uses, speed, atk, _ = NATIVE[mid]
    v, s = VANILLA[band], SILENT_GEAR[band]
    raw = {}
    if uses:
        raw["dur"] = uses * s[0] / v[0]
    raw["speed"] = speed * s[1] / v[1]
    raw["atk"] = atk * s[2] / v[2]
    lo_hi = dict(zip(("dur", "atk", "speed"), ladder[band][:3]))
    limited = {}
    for k, val in raw.items():
        lo, hi = lo_hi[k]
        limited[k] = min(max(val, lo * (1 - BAND_SLACK)), hi * (1 + BAND_SLACK))
    return raw, limited, band


# Kept as they are though they have gear of their own (approved in the 2026-12 balance review)
KEEP = {"void_metal"}       # Thaumaturge's void tools repair themselves, hence their 150 durability

# Moved up a tier in the 2026-12 balance review: their own gear is that strong (material -> harvest tier)
TIER_MOVES = {"buddysteel": "diamond", "inferium": "diamond", "prudentium": "diamond", "tertium": "netherite",
              "perfect_buddysteel": "netherite", "ghost_ingot": "netherite"}
# Gobber's own harvest tier sits in the netherite band from now on (its tools: 3800 uses, +9 attack)
BAND_MOVES = {"gobber": "netherite"}

# A material crafted from another is no weaker than it, stat by stat (found by the review's recipe check)
RECIPE_FLOORS = {"duratium": "adamant", "weather_crystal": "ender_crystal"}
