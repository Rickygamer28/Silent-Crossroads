"""Which materials got buffed and which got nerfed since the last CurseForge release, for the changelog.

    python3 tools/balance_changelog.py [release commit]   (default: tools/last_release.txt)

Compares every Silent Gear material file with the one at the release's commit, stat by stat (all parts; rarity and
enchantability aside). Buffed: every stat that changed went up. Nerfed: every one went down. Both: some of each.
Materials new since the release aren't listed. Writes build/balance-changes.md and prints it. After a release,
put its commit and version in tools/last_release.txt.
"""
import json
import os
import subprocess
import sys

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MATS = "src/main/resources/data/silentcrossroads/silentgear_materials"
LANG = os.path.join(ROOT, "src/main/resources/assets/silentcrossroads/lang/en_us.json")
SKIP = {"rarity", "enchantment_value", "charging_value"}


def stats(j):
    out = {}
    for part, props in (j or {}).get("properties", {}).items():
        for stat, v in props.items():
            if stat in SKIP:
                continue
            x = v.get("value") if isinstance(v, dict) else v
            if isinstance(x, (int, float)) and not isinstance(x, bool):
                out[(part, stat)] = x
    return out


def main():
    ref, version = (sys.argv[1], sys.argv[1]) if len(sys.argv) > 1 else open(os.path.join(ROOT, "tools/last_release.txt")).read().split()[:2]
    lang = json.load(open(LANG))
    old_files = set(subprocess.check_output(["git", "ls-tree", "--name-only", ref, MATS + "/"], cwd=ROOT).decode().split())
    buffed, nerfed, both = [], [], []
    for f in sorted(os.listdir(os.path.join(ROOT, MATS))):
        path = f"{MATS}/{f}"
        if not f.endswith(".json") or path not in old_files:
            continue
        old = stats(json.loads(subprocess.check_output(["git", "show", f"{ref}:{path}"], cwd=ROOT)))
        new = stats(json.load(open(os.path.join(ROOT, path))))
        up = any(new.get(k, 0) > old.get(k, 0) + 1e-9 for k in set(old) | set(new))
        down = any(new.get(k, 0) < old.get(k, 0) - 1e-9 for k in set(old) | set(new))
        name = lang.get(f"material.silentcrossroads.{f[:-5]}", f[:-5].replace("_", " ").title())
        if up and down:
            both.append(name)
        elif up:
            buffed.append(name)
        elif down:
            nerfed.append(name)
    out = [f"## Balance changes since {version}", ""]
    for title, names in (("Buffed", buffed), ("Nerfed", nerfed), ("Some stats up, some down", both)):
        if names:
            out += [f"**{title} ({len(names)}):** " + ", ".join(sorted(names, key=str.lower)), ""]
    text = "\n".join(out).rstrip() + "\n"
    os.makedirs(os.path.join(ROOT, "build"), exist_ok=True)
    open(os.path.join(ROOT, "build/balance-changes.md"), "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
