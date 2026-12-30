"""Download mods for the server test from Modrinth, with their required dependencies.

    python3 modrinth.py <mods dir> slug[@filter] [?slug[@filter]] ...

Each mod is the newest NeoForge 1.21.1 version whose version number contains the filter (any version without one).
Required dependencies are fetched the same way, once each. A slug starting with "?" is optional: if Modrinth has no
version for it, the script says so and goes on instead of failing. A slug starting with "=" is fetched without its
dependencies (for a mod whose libraries are already in the folder from CurseForge, which a second copy would break).
"""
import json
import os
import sys
import urllib.request

API = "https://api.modrinth.com/v2"
QUERY = '?loaders=["neoforge"]&game_versions=["1.21.1"]'


def get(url):
    req = urllib.request.Request(url.replace('"', "%22").replace("[", "%5B").replace("]", "%5D"),
                                 headers={"User-Agent": "Rickygamer28/Silent-Crossroads server test"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def versions(project):
    try:
        return get(f"{API}/project/{project}/version{QUERY}")
    except Exception as e:  # unknown project, or no versions for this loader
        print(f"  {project}: {e}")
        return []


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    done = set()
    failed = []

    def fetch(project, wanted="", optional=False, why="", deps=True):
        if project in done:
            return
        done.add(project)
        vs = [v for v in versions(project) if wanted in v["version_number"]]
        if not vs:
            msg = f"no NeoForge 1.21.1 version of {project}" + (f" matching {wanted}" if wanted else "") + why
            if optional:
                print(f"SKIPPED (optional): {msg}")
            else:
                failed.append(msg)
            return
        v = vs[0]
        f = next((f for f in v["files"] if f.get("primary")), v["files"][0])
        print(f"{project} {v['version_number']} -> {f['filename']}{why}")
        urllib.request.urlretrieve(f["url"], os.path.join(out, f["filename"]))
        done.add(v["project_id"])
        for d in v.get("dependencies", []) if deps else []:
            if d.get("dependency_type") == "required" and d.get("project_id") and d["project_id"] not in done:
                fetch(d["project_id"], why=f" (needed by {project})")

    for arg in sys.argv[2:]:
        optional = arg.startswith("?")
        deps = not arg.lstrip("?").startswith("=")
        slug, _, wanted = arg.lstrip("?=").partition("@")
        fetch(slug, wanted, optional, deps=deps)

    if failed:
        print("\n".join(["FAILED:"] + failed))
        sys.exit(1)


if __name__ == "__main__":
    main()
