"""Builds tools/material_index.json: for each Silent Crossroads material (not the alloys), the mod it comes from
and one item it's made from, for the guide's Materials by Mod pages (tools/guide.py).

  python3 tools/material_index.py PACK_INDEX.json [OWNERS.json]

PACK_INDEX: {"tags": {"ns:path": [ids or #tags]}} from the mods of a pack (tools/build_jarindex.py makes one), for the
common tags other mods fill. OWNERS: {"owner": {material: mod}} to settle materials whose items come from several
mods. Without them, our own tag files decide.
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "..", "src", "main", "resources", "data")
sys.path.insert(0, HERE)
from alloy_defs import ALLOYS  # noqa: E402

# item namespaces that aren't the mod id they need
MOD_OF_NAMESPACE = {"thaumaturgetinker": "thaumaturge_tinkerer"}


def repo_tag(tag, seen=None):
    seen = seen or set()
    if tag in seen:
        return []
    seen.add(tag)
    ns, path = tag.split(":", 1)
    f = os.path.join(R, ns, "tags", "item", path + ".json")
    if not os.path.exists(f):
        return []
    out = []
    for v in json.load(open(f))["values"]:
        v = v["id"] if isinstance(v, dict) else v
        out += repo_tag(v[1:], seen) if v.startswith("#") else [v]
    return out


def main():
    pack = json.load(open(sys.argv[1]))["tags"] if len(sys.argv) > 1 else {}
    owners = json.load(open(sys.argv[2]))["owner"] if len(sys.argv) > 2 else {}

    def pack_tag(tag, seen=None):
        seen = seen or set()
        if tag in seen:
            return []
        seen.add(tag)
        out = []
        for v in pack.get(tag, []):
            out += pack_tag(v[1:], seen) if v.startswith("#") else [v]
        return out

    alloys = {a.id for a in ALLOYS}
    index = {}
    for f in sorted(glob.glob(os.path.join(R, "silentcrossroads", "silentgear_materials", "*.json"))):
        mid = os.path.basename(f)[:-5]
        if mid in alloys:
            continue
        ing = json.load(open(f))["crafting"]["ingredient"]
        items = [ing["item"]] if "item" in ing else (repo_tag(ing["tag"]) or pack_tag(ing["tag"])) if "tag" in ing else []
        if not items:
            continue
        if "tag" in ing:
            items += [i for i in pack_tag(ing["tag"]) if i not in items]
        mod = owners.get(mid)
        own = [i for i in items if mod and MOD_OF_NAMESPACE.get(i.split(":")[0], i.split(":")[0]) == mod]
        item = (own or [i for i in items if not i.startswith("minecraft:")] or items)[0]
        if not own and not item.startswith("minecraft:"):
            mod = None  # none of the owner's items: the guide shows the item, so it goes under the item's mod
        mod = mod or item.split(":")[0]
        index[mid] = {"mod": MOD_OF_NAMESPACE.get(mod, mod), "item": item}
    json.dump(index, open(os.path.join(HERE, "material_index.json"), "w"), indent=1, sort_keys=True)
    print(f"material index: {len(index)} materials from {len({v['mod'] for v in index.values()})} mods")


if __name__ == "__main__":
    main()
