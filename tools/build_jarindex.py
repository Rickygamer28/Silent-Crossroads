"""Index every item tag in a mods folder's jars: {"tags": {"ns:path": [item ids]}} (what tools/group5.py reads).

generate_all.sh needs it (and dragoni7's Silent-Compat, branch 1.20.1, at /home/claude/ref/dragoni-compat):
  python3 -I tools/build_jarindex.py "<pack>/mods" /home/claude/scripts/jarindex1.json silentcrossroads
The last argument leaves out jars whose name contains it (an older Silent Crossroads in the pack)."""
import json, os, sys, zipfile, re
mods, out = sys.argv[1], sys.argv[2]
skip = set(sys.argv[3].split(",")) if len(sys.argv) > 3 and sys.argv[3] else set()
tags = {}
pat = re.compile(r"^data/([^/]+)/tags/items?/(.+)\.json$")
for jar in sorted(os.listdir(mods)):
    if not jar.endswith(".jar") or any(s in jar for s in skip):
        continue
    with zipfile.ZipFile(os.path.join(mods, jar)) as z:
        for n in z.namelist():
            m = pat.match(n)
            if not m:
                continue
            try:
                d = json.loads(z.read(n).decode("utf-8-sig"))
            except Exception:
                continue
            vals = []
            for v in d.get("values", []):
                v = v.get("id") if isinstance(v, dict) else v
                if isinstance(v, str):
                    vals.append(v)
            tags.setdefault(f"{m.group(1)}:{m.group(2)}", []).extend(vals)
json.dump({"tags": tags}, open(out, "w"))
print(len(tags), "tags")
