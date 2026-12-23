#!/bin/sh
# Regenerates every generated data file, in order: each step builds on the files the one before wrote.
set -e
cd "$(dirname "$0")"
python3 port_materials.py
python3 add_metals.py
python3 parts.py
python3 alloys.py
python3 casts.py
python3 drill.py
python3 art/drill_art.py      # the drill's 3D models (every upgrade look and spin frame), icons and blueprint
python3 traits.py
python3 bonuses.py      # alloy set bonuses and trait combos (BonusData.java, tooltip text)
python3 foundry_all.py
python3 dynlights.py    # LambDynamicLights light levels (DynamicLightData.java)
python3 extras.py       # second ingredients (MA gemstones, attuned crystals)
python3 balance.py --report > /tmp/balance_report.txt
python3 alloys.py --restat > /tmp/alloy_restat.txt   # alloys from their balanced metals
python3 difficulty_info.py   # how hard each material is to get, for the JEI/EMI pages and the guide
python3 tag_names.py     # names for every tag we ship (recipe viewers show them)
python3 guide.py         # after everything it describes: traits, stats, melting temperatures, bonuses
python3 guide_theme.py
python3 alloy_switch.py   # the alloy condition on each alloy's recipes, loot and advancement (disabled_alloys)
python3 mod_aliases.py   # last: data for one mod works with the other mod that ships the same materials
python3 balance_check.py    # every balanced material checked; stops the build on a hard failure
python3 trait_audit.py --check   # no trait on a part where it can never work (trait rework)
python3 material_review.py --check   # no part with a redundant, wasted or crowded trait set (trait rework step 7)
python3 trait_power.py --check       # every trait within a quarter to three times the median strength
