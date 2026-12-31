"""Bring .github/test-pack-mods.txt in line with the test pack's CurseForge minecraftinstance.json.

    python3 .github/scripts/sync_test_pack.py <minecraftinstance.json> [--write]

Every listed mod gets the file the pack has installed. Listed mods the pack doesn't have, and pack mods the list
doesn't have, are reported (not changed): some are left out on purpose (client-only mods, mods that crash a dedicated
server, the mods the workflow downloads itself), so those stay a decision. Without --write it only reports.
"""
import json
import sys

# in the pack, but not in the list on purpose
NOT_LISTED = {
    297039: "Silent Gear (the workflow pins it: gradle.properties)",
    1184570: "Productive Metalworks (the workflow pins it)",
    1199188: "Silent Gear Metalworks (the workflow pins it)",
    1875028: "Silent Crossroads (the build under test)",
    394468: "Sodium (client only)",
    393442: "LambDynamicLights (client only)",
    438005: "Caverns & Chasms (crashes a dedicated server; see the list)",
    1786566: "Thaumic Additions CE (its file was removed from CurseForge; see the list)",
}


def main():
    path = sys.argv[1]
    write = "--write" in sys.argv
    pack = {}
    for a in json.load(open(path, encoding="utf-8"))["installedAddons"]:
        f = a.get("installedFile") or {}
        pack[a["addonID"]] = (f.get("id"), f.get("fileName"), a.get("name"))
    out, changed, gone, seen = [], [], [], set()
    lst = ".github/test-pack-mods.txt"
    for line in open(lst, encoding="utf-8").read().splitlines():
        parts = line.split()
        if len(parts) != 3 or line.startswith("#"):
            out.append(line)
            continue
        slug, pid, fid = parts
        seen.add(int(pid))
        if int(pid) not in pack:
            gone.append(slug)
            out.append(line)
            continue
        new = pack[int(pid)][0]
        if new != int(fid):
            changed.append((slug, fid, new, pack[int(pid)][1]))
            line = f"{slug} {pid} {new}"
        out.append(line)
    print(f"{len(changed)} mods on another file than the pack's:")
    for slug, old, new, name in changed:
        print(f"  {slug}: {old} -> {new} ({name})")
    print("listed, not in the pack:", ", ".join(gone) or "none")
    extra = [(pid, v) for pid, v in pack.items() if pid not in seen and pid not in NOT_LISTED]
    print("in the pack, not listed:", ", ".join(f"{v[2]} ({pid} {v[0]}, {v[1]})" for pid, v in extra) or "none")
    if write:
        open(lst, "w", encoding="utf-8").write("\n".join(out) + "\n")
        print(f"wrote {lst}")


if __name__ == "__main__":
    main()
