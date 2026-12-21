"""Puts {"type": "silentcrossroads:alloy", "alloy": <id>} on every data file made for one Crossroads alloy (recipes,
loot tables, advancements), next to the mod_loaded conditions it already has. The condition (AlloyCondition.java) is
false when the startup config leaves the alloy out (disabled_alloys), so nothing is left that names its missing items.

A file is one alloy's when it has neoforge:conditions and names that alloy's ingot, block, ingot/block tag or molten
fluid. Files that name several alloys are listed and left alone. Run after the generators that write those files
(generate_all.sh):  python3 tools/alloy_switch.py
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from alloy_defs import ALLOYS  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..", "src", "main", "resources")
NS = "silentcrossroads"
IDS = {a.id for a in ALLOYS}
PATTERNS = [re.compile(p) for p in (
    rf'"{NS}:([a-z0-9_]+)_(?:ingot|block)"',
    r'"#?c:(?:ingots|storage_blocks)/([a-z0-9_]+)"',
    rf'"#?(?:c|{NS}):molten_([a-z0-9_]+)"',
)]


def alloys_named(text):
    found = set()
    for p in PATTERNS:
        for m in p.finditer(text):
            if m.group(1) in IDS:
                found.add(m.group(1))
    return found


def data_dirs():
    yield os.path.join(ROOT, "data")
    compat = os.path.join(ROOT, "compat")
    if os.path.isdir(compat):
        for mod in sorted(os.listdir(compat)):
            d = os.path.join(compat, mod, "data")
            if os.path.isdir(d):
                yield d


def main():
    changed = switched = 0
    shared = []
    for base in data_dirs():
        for dirpath, dirnames, files in os.walk(base):
            dirnames.sort()
            rel = os.path.relpath(dirpath, base).replace(os.sep, "/")
            if "/tags" in "/" + rel or rel.endswith("silentgear_materials"):
                continue
            for name in sorted(files):
                if not name.endswith(".json"):
                    continue
                path = os.path.join(dirpath, name)
                with open(path, encoding="utf-8") as fh:
                    text = fh.read()
                try:
                    data = json.loads(text)
                except ValueError:
                    continue
                if not isinstance(data, dict) or not isinstance(data.get("neoforge:conditions"), list):
                    continue
                named = alloys_named(text)
                if not named:
                    continue
                if len(named) > 1:
                    shared.append((os.path.relpath(path, ROOT), sorted(named)))
                    continue
                alloy = next(iter(named))
                cond = {"type": f"{NS}:alloy", "alloy": alloy}
                switched += 1
                conds = data["neoforge:conditions"]
                if cond in conds:
                    continue
                conds.append(cond)
                # written like the generators write: 2-space indent, keys in their order, a newline at the end
                with open(path, "w", encoding="utf-8") as fh:
                    json.dump(data, fh, indent=2)
                    fh.write("\n")
                changed += 1
    print(f"alloy_switch: {switched} alloy files carry the alloy condition ({changed} updated)")
    for path, named in shared:
        print(f"  left alone, names several alloys: {path}: {', '.join(named)}")


if __name__ == "__main__":
    main()
