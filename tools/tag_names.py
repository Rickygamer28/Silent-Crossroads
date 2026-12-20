"""Names for every item and fluid tag this mod ships, so recipe viewers can show them: EMI logs an error for each tag
without one (tag.item.<namespace>.<path with dots>). Adds missing keys to the English lang file, and refreshes a
name it wrote as a placeholder (from the tag path) once the material it names has a real name; names written by
hand are never overwritten. Writes the file sorted, like every other generator, so one run is always enough.

  python3 tools/tag_names.py
"""
import glob
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "src", "main", "resources")
NS = "silentcrossroads"
LANG = os.path.join(RES, "assets", NS, "lang", "en_us.json")

FORMS = {  # c:<form>/<thing>: how the name reads
    "ingots": "{} Ingots", "nuggets": "{} Nuggets", "storage_blocks": "{} Storage Blocks", "gems": "{} Gems",
    "dusts": "{} Dusts", "raw_materials": "Raw {}", "ores": "{} Ores", "rods": "{} Rods", "plates": "{} Plates",
    "gears": "{} Gears", "wires": "{} Wires", "storage_blocks/raw": "Raw {} Blocks",
}
OWN = {  # this mod's own tags
    "alloy_ingots": "Crossroads Alloy Ingots", "alloy_blocks": "Crossroads Alloy Blocks", "casts": "Add-on Part Casts",
}


def title(s):
    return " ".join(w.capitalize() for w in re.split(r"[_\-]+", s) if w)


def main():
    lang = json.load(open(LANG, encoding="utf-8"))

    def thing(path):
        """A readable name for the last part of a tag path, from a material's name when there is one."""
        return lang.get(f"material.{NS}.{path}") or lang.get(f"material.silentgear.{path}") or title(path)

    added = 0
    for kind in ("item", "fluid"):
        files = glob.glob(os.path.join(RES, "**", "tags", kind, "**", "*.json"), recursive=True)
        for f in sorted(files):
            rel = os.path.relpath(f, RES).replace(os.sep, "/")
            m = re.search(rf"data/([^/]+)/tags/{kind}/(.+)\.json$", rel)
            if not m:
                continue
            ns, path = m.group(1), m.group(2)
            parts = path.split("/")
            # only our own tags and the common ones for materials we add; other mods name their own tags
            ours = ns == NS or (ns == "c" and (kind == "fluid" and path.startswith("molten_")
                                               or len(parts) >= 2 and "/".join(parts[:-1]) in FORMS))
            if not ours:
                continue
            key = f"tag.{kind}.{ns}.{path.replace('/', '.')}"
            parts = path.split("/")
            if kind == "fluid":
                name = "Molten " + thing(path[len("molten_"):]) if path.startswith("molten_") else title(parts[-1])
            elif ns == NS and path in OWN:
                name = OWN[path]
            elif ns == NS and parts[0] == "materials":
                name = thing(parts[-1])
            elif len(parts) >= 2 and "/".join(parts[:-1]) in FORMS:
                name = FORMS["/".join(parts[:-1])].format(thing(parts[-1]))
            else:
                name = " ".join(title(p) for p in parts)
            if key in lang:
                # keep it unless it is the placeholder this tool would write without the material's name
                placeholder = name.replace(thing(parts[-1]), title(parts[-1]))
                if lang[key] == name or lang[key] != placeholder:
                    continue
            lang[key] = name
            added += 1
    with open(LANG, "w", encoding="utf-8") as out:
        json.dump(lang, out, indent=2, sort_keys=True)
        out.write("\n")
    print(f"tag names: {added} added or refreshed")


if __name__ == "__main__":
    main()
