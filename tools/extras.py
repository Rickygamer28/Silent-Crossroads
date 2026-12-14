"""Last step: lets a few main materials be made from a second item too, by giving them their own ingredient tag that
holds their usual tag plus the extra items. Runs after the foundry and casting steps so their recipes keep the
material's own ingot or gem tag.

- Mystical Agriculture's gemstones count as the ingots of their tier (inferium gemstone = inferium ingot).
- Astral Sorcery's attuned crystals count as the plain crystals.
"""
import json
import os

ROOT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
NS = "silentcrossroads"

EXTRAS = {
    **{t: [f"#c:gems/{t}"] for t in ("inferium", "prudentium", "tertium", "imperium", "supremium",
                                     "awakened_supremium", "insanium", "soulium", "prosperity")},
    "rock_crystal": ["astralsorcery:attuned_rock_crystal"],
    "celestial_crystal": ["astralsorcery:attuned_celestial_crystal"],
}

# items a material's usual tag also holds but that make another material (NeoForge tags can remove entries):
# AE2 puts the charged crystal in c:gems/certus_quartz too, but it is the Charged Certus Quartz material
REMOVE = {"certus_quartz": ["ae2:charged_certus_quartz_crystal"]}


def write(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=2, sort_keys=True)
        f.write("\n")


def tags():
    """Other mods' item tags that Silent Gear gear belongs in (tools/compat_036.py TAGS)."""
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from compat_036 import TAGS
    for path, items in TAGS.items():
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        write(full, {"replace": False, "values": [{"id": i, "required": False} for i in items]})
    return len(TAGS)


def main():
    for mid, extra in {**EXTRAS, **{m: [] for m in REMOVE if m not in EXTRAS}}.items():
        path = os.path.join(ROOT, f"data/{NS}/silentgear_materials/{mid}.json")
        mat = json.load(open(path))
        ing = mat["crafting"]["ingredient"]
        own = f"{NS}:materials/{mid}"
        if ing.get("tag") == own:
            continue  # already done (the generators rewrite the file each run, so this only guards a second run)
        first = "#" + ing["tag"] if "tag" in ing else ing["item"]
        tag_path = os.path.join(ROOT, f"data/{NS}/tags/item/materials/{mid}.json")
        os.makedirs(os.path.dirname(tag_path), exist_ok=True)
        tag = {"replace": False, "values": [first] + [{"id": i, "required": False} for i in extra]}
        if mid in REMOVE:
            tag["remove"] = [{"id": i, "required": False} for i in REMOVE[mid]]
        write(tag_path, tag)
        mat["crafting"]["ingredient"] = {"tag": own}
        write(path, mat)
    print(len(EXTRAS), "materials with extra ingredients,", len(REMOVE), "narrowed;", tags(), "tags for other mods")


main()
