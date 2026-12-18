"""Mods that ship the same materials under another mod id: data written for one mod also works with the other.

Run last by generate_all.sh, over what the other generators wrote. For each alias:
- a recipe or advancement that needs the main mod (a neoforge:mod_loaded condition) and names none of its items
  directly (only tags) needs either mod instead (neoforge:or);
- one that names the main mod's items (a casting result, say) is kept, and a twin is written for the other mod,
  with its item ids, that only loads when the main mod isn't installed (so there are never two);
- guide book flags use a config flag that Silent Crossroads sets when either mod is loaded (Patchouli flags can't
  nest an OR in an AND);
- alloys.json and AlloyData.java list the mods as "main|other" (any of them, AlloyItems).
Item tags need nothing: their entries are optional and list both mods' items.
"""
import glob
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main")
RES = os.path.join(ROOT, "resources")

# main mod id: (other mod id, the guide's config flag, {main item path: other item path})
ALIASES = {
    "thaumaturge_tinkerer": ("thaumaturgictinkerer", "silentcrossroads_tinkerer", {
        "ichor": "ichor", "ichor_cloth": "ichor_cloth", "spellbinding_cloth": "spell_cloth",
        "ichorcloth_rod": "ichorcloth_rod", "sky_pearl": "sky_pearl",
        "ichor_ingot": "ichorium_ingot", "ichor_nugget": "ichorium_nugget", "ichor_block": "ichorium_block"}),
}
TWIN_SUFFIX = "__alt_"


def loaded(mod):
    return {"type": "neoforge:mod_loaded", "modid": mod}


def walk(obj, fn):
    if isinstance(obj, dict):
        return fn({k: walk(v, fn) for k, v in obj.items()})
    if isinstance(obj, list):
        return [walk(v, fn) for v in obj]
    return obj


def strings(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k != "neoforge:conditions":
                yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)
    elif isinstance(obj, str):
        yield obj


def needs(conditions, mod):
    return any(c == loaded(mod) for c in conditions or [])


def run():
    data_files = [f for f in glob.glob(os.path.join(RES, "data", "**", "*.json"), recursive=True)
                  if "/tags/" not in f.replace(os.sep, "/") and TWIN_SUFFIX not in f]
    for f in glob.glob(os.path.join(RES, "data", "**", f"*{TWIN_SUFFIX}*.json"), recursive=True):
        os.remove(f)                                  # twins from an earlier run
    widened = twins = 0
    for f in data_files:
        try:
            d = json.load(open(f))
        except Exception:
            continue
        if not isinstance(d, dict):
            continue
        changed = False
        for main, (other, _flag, items) in ALIASES.items():
            cond = d.get("neoforge:conditions")
            if not needs(cond, main):
                continue
            named = [s for s in strings(d) if s.startswith(main + ":")]
            if not named:
                d["neoforge:conditions"] = [{"type": "neoforge:or", "values": [loaded(main), loaded(other)]}
                                            if c == loaded(main) else c for c in cond]
                changed = True
                widened += 1
                continue
            if any(s.split(":", 1)[1] not in items for s in named):
                continue                              # an item the other mod doesn't have: main mod only

            def swap(o):
                return {k: (f"{other}:{items[v.split(':', 1)[1]]}" if isinstance(v, str) and v.startswith(main + ":")
                            else v) for k, v in o.items()}
            twin = walk({k: v for k, v in d.items() if k != "neoforge:conditions"}, swap)
            twin = {"neoforge:conditions": [loaded(other) if c == loaded(main) else c for c in cond]
                    + [{"type": "neoforge:not", "value": loaded(main)}], **twin}
            base, ext = os.path.splitext(f)
            with open(f"{base}{TWIN_SUFFIX}{other}{ext}", "w") as out:
                json.dump(twin, out, indent=2)
                out.write("\n")
            twins += 1
        if changed:
            with open(f, "w") as out:
                json.dump(d, out, indent=2)
                out.write("\n")
    # guide flags
    flags = 0
    for f in glob.glob(os.path.join(RES, "assets", "*", "patchouli_books", "**", "*.json"), recursive=True):
        s = open(f).read()
        t = s
        for main, (_other, flag, _items) in ALIASES.items():
            # "&mod:..." (an AND of one) marks a page that is only for that mod, so it stays
            t = re.sub(rf'(?<!&)mod:{main}(?=[,"])', flag, t)
        if t != s:
            open(f, "w").write(t)
            flags += 1
    # alloy mod lists
    for f in (os.path.join(RES, "assets", "silentcrossroads", "alloys.json"),
              os.path.join(ROOT, "java", "io", "github", "rickygamer28", "silentcrossroads", "AlloyData.java")):
        if not os.path.exists(f):
            continue
        s = open(f).read()
        for main, (other, _flag, _items) in ALIASES.items():
            s = s.replace(f'"{main}"', f'"{main}|{other}"')
        open(f, "w").write(s)
    print(f"mod aliases: {widened} recipes widened to either mod, {twins} twins for the other mod, {flags} guide files")


if __name__ == "__main__":
    run()
