"""The newest Minecraft 1.21.1 NeoForge file of each CurseForge mod in a list, for the mod update test.

    python3 latest_mods.py <list in> <list out> <report.md>

Lists are lines of "slug project_id file_id" (as .github/test-pack-mods.txt). Looks each project up on the CFWidget
API (public, no key), takes its newest release or beta file for 1.21.1 and NeoForge, and writes the same list with
those files. A mod it can't look up keeps its file and is named in the report. The report is a Markdown table of the
mods with a newer file.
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


def fits(f):
    versions = [v.lower() for v in f.get("versions", [])]
    return "1.21.1" in versions and "neoforge" in versions and f.get("type", "release") in ("release", "beta")


def main():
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
