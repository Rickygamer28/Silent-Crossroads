"""Mods that ship the same materials under another mod id: data written for one mod also works with the other.

Run last by generate_all.sh, over what the other generators wrote. For each alias:
- a recipe or advancement that needs the main mod (a neoforge:mod_loaded condition) and names none of its items
  directly (only tags) needs any of the mods instead (neoforge:or);
- one that names the main mod's items (a casting result, say) is kept, and a twin is written for each other mod,
  with its item ids, that only loads when neither the main mod nor an earlier other mod is installed (so there are
  never two);
- guide book flags use a config flag that Silent Crossroads sets when either mod is loaded (Patchouli flags can't
  nest an OR in an AND);
- alloys.json and AlloyData.java list the mods as "main|other|..." (any of them, AlloyItems).
Item tags need nothing: their entries are optional and list both mods' items.
"""
import glob
import json
import os
import re

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "main")
RES = os.path.join(ROOT, "resources")

# main mod id: (the guide's config flag, [(other mod id, {main item path: other item path}), ...])
_TINKERER = {"ichor": "ichor", "ichor_cloth": "ichor_cloth", "spellbinding_cloth": "spell_cloth",
             "ichorcloth_rod": "ichorcloth_rod", "sky_pearl": "sky_pearl"}
ALIASES = {
    "thaumaturge_tinkerer": ("silentcrossroads_tinkerer", [
        ("thaumaturgictinkerer", {**_TINKERER, "ichor_ingot": "ichorium_ingot", "ichor_nugget": "ichorium_nugget",
                                  "ichor_block": "ichorium_block"}),
        ("thaumaturgetinker", {**_TINKERER, "ichor_ingot": "ichorium", "ichor_nugget": "ichor_nugget"}),
    ]),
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
        for main, (_flag, others) in ALIASES.items():
            cond = d.get("neoforge:conditions")
            if not needs(cond, main):
                continue
            named = [s for s in strings(d) if s.startswith(main + ":")]
            if not named:
                d["neoforge:conditions"] = [{"type": "neoforge:or", "values": [loaded(main)] + [loaded(o) for o, _ in others]}
                                            if c == loaded(main) else c for c in cond]
                changed = True
                widened += 1
                continue
            before = [main]  # each twin loads only when no mod before it in the list is installed, so never two
            for other, items in others:
                if any(s.split(":", 1)[1] not in items for s in named):
                    before.append(other)
                    continue                          # an item this mod doesn't have: not for it

                def swap(o, other=other, items=items):
                    return {k: (f"{other}:{items[v.split(':', 1)[1]]}" if isinstance(v, str) and v.startswith(main + ":")
                                else v) for k, v in o.items()}
                twin = walk({k: v for k, v in d.items() if k != "neoforge:conditions"}, swap)
                twin = {"neoforge:conditions": [loaded(other) if c == loaded(main) else c for c in cond]
                        + [{"type": "neoforge:not", "value": loaded(m)} for m in before], **twin}
                base, ext = os.path.splitext(f)
                with open(f"{base}{TWIN_SUFFIX}{other}{ext}", "w") as out:
                    json.dump(twin, out, indent=2)
                    out.write("\n")
                twins += 1
                before.append(other)
        if changed:
            with open(f, "w") as out:
                json.dump(d, out, indent=2)
                out.write("\n")
    # guide flags
    flags = 0
    for f in glob.glob(os.path.join(RES, "assets", "*", "patchouli_books", "**", "*.json"), recursive=True):
        s = open(f).read()
        t = s
        for main, (flag, _others) in ALIASES.items():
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
        for main, (_flag, others) in ALIASES.items():
            s = s.replace(f'"{main}"', '"' + "|".join([main] + [o for o, _ in others]) + '"')
        open(f, "w").write(s)
    print(f"mod aliases: {widened} recipes widened to either mod, {twins} twins for the other mod, {flags} guide files")


if __name__ == "__main__":
    run()
