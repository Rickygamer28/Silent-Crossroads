"""The newest Minecraft 1.21.1 NeoForge file of each CurseForge mod in a list, for the mod update test.

    python3 latest_mods.py <list in> <list out> <report.md>

Lists are lines of "slug project_id file_id" (as .github/test-pack-mods.txt). Looks each project up on the CFWidget
API (public, no key), takes its newest release or beta file for 1.21.1 and NeoForge, and writes the same list with
those files. A mod it can't look up keeps its file and is named in the report. The report is a Markdown table of the
mods with a newer file.

    python3 latest_mods.py --unpinned <list in> <list out> <report.md>

Only the lines not pinned yet: a project id of 0 is looked up by the CurseForge slug, a file id of 0 becomes the newest
1.21.1 NeoForge file (an alpha when the mod has nothing newer). Every other line is kept as it is. The report gives
the pinned lines, to copy into .github/test-pack-mods.txt. A mod it can't pin fails the run.
"""
import json
import sys
import time
import urllib.request


def project(pid):
    for attempt in range(6):
        try:
            req = urllib.request.Request(f"https://api.cfwidget.com/{pid}",
                                         headers={"User-Agent": "Rickygamer28/Silent-Crossroads mod update test"})
            with urllib.request.urlopen(req, timeout=60) as r:
                if r.status == 200:
                    return json.load(r)
        except Exception as e:  # 202 while CFWidget fetches a project it hasn't seen, or a passing error
            print(f"  {pid}: {e}")
        time.sleep(10 * (attempt + 1))
    return None


def by_slug(slug):
    """A project by its CurseForge slug, for a mod whose project id isn't known yet."""
    for attempt in range(6):
        try:
            req = urllib.request.Request(f"https://api.cfwidget.com/minecraft/mc-mods/{slug}",
                                         headers={"User-Agent": "Rickygamer28/Silent-Crossroads mod update test"})
            with urllib.request.urlopen(req, timeout=60) as r:
                if r.status == 200:
                    return json.load(r)
        except Exception as e:
            print(f"  {slug}: {e}")
        time.sleep(10 * (attempt + 1))
    return None


def fits(f, types=("release", "beta")):
    versions = [v.lower() for v in f.get("versions", [])]
    return "1.21.1" in versions and "neoforge" in versions and f.get("type", "release") in types


def pin(src, dst, report):
    lines, pinned, failed = [], [], []
    for line in open(src):
        parts = line.split()
        if len(parts) != 3 or line.startswith("#") or (parts[1] != "0" and parts[2] != "0"):
            lines.append(line.rstrip("\n"))
            continue
        slug, pid, fid = parts
        data = by_slug(slug) if pid == "0" else project(pid)
        files = [f for f in (data or {}).get("files", []) if fits(f)] or \
                [f for f in (data or {}).get("files", []) if fits(f, ("alpha",))]
        if not data or not data.get("id") or not files:
            failed.append(slug)
            continue
        newest = max(files, key=lambda f: f["id"]) if fid == "0" else {"id": int(fid), "name": fid}
        new = f"{slug} {data['id']} {newest['id']}"
        pinned.append((data.get("title", slug), newest["name"], new))
        lines.append(new)
    open(dst, "w").write("\n".join(lines) + "\n")
    out = [f"### {len(pinned)} mods pinned", "", "| Mod | File |", "|---|---|"] + \
          [f"| {t} | {n} |" for t, n, _ in pinned] + ["", "```"] + [l for _, _, l in pinned] + ["```"]
    if failed:
        out += ["", "Couldn't pin: " + ", ".join(failed)]
    open(report, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    if failed:
        print("::error::couldn't pin " + ", ".join(failed))
        sys.exit(1)


def main():
    if sys.argv[1] == "--unpinned":
        pin(*sys.argv[2:5])
        return
    src, dst, report = sys.argv[1:4]
    lines, updates, unknown = [], [], []
    for line in open(src):
        parts = line.split()
        if len(parts) != 3 or line.startswith("#"):
            lines.append(line.rstrip("\n"))
            continue
        slug, pid, fid = parts
        data = project(pid)
        files = [f for f in (data or {}).get("files", []) if fits(f)]
        if not files:
            unknown.append(slug)
            lines.append(line.rstrip("\n"))
            continue
        newest = max(files, key=lambda f: f["id"])
        if newest["id"] > int(fid):
            old = next((f for f in data["files"] if f["id"] == int(fid)), None)
            updates.append((data.get("title", slug), old["name"] if old else fid, newest["name"]))
            lines.append(f"{slug} {pid} {newest['id']}")
        else:
            lines.append(line.rstrip("\n"))
    open(dst, "w").write("\n".join(lines) + "\n")
    out = [f"### {len(updates)} mods have a newer file than the test pack's", ""]
    if updates:
        out += ["| Mod | Test pack | Newest |", "|---|---|---|"] + [f"| {t} | {a} | {b} |" for t, a, b in sorted(updates)]
    if unknown:
        out += ["", "Couldn't look up (kept the test pack's file): " + ", ".join(unknown)]
    open(report, "w").write("\n".join(out) + "\n")
    print("\n".join(out))
    if len(unknown) > len(lines) // 2:
        print("::error::most mods couldn't be looked up")
        sys.exit(1)


if __name__ == "__main__":
    main()
