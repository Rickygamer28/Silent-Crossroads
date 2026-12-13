"""Checks that a cube model is all one piece: every element touches or overlaps another, through any rotation.

Two elements with the same rotation (or none) are compared exactly, as boxes in that rotation's frame, and join
when they touch or overlap (within `gap`). Elements with different rotations are sampled as points 0.1 px apart
and join when the clouds come within `gap` + 0.1 px. Returns the groups of elements; one group means one piece.
"""
import math
import numpy as np
from scipy.spatial import cKDTree

def _points(el, step=0.1):
    lo, hi = np.array(el["from"], float), np.array(el["to"], float)
    axes = [np.linspace(lo[i], hi[i], max(2, int(math.ceil((hi[i] - lo[i]) / step)) + 1)) for i in range(3)]
    faces = []
    for i in range(3):              # the six faces only: touching happens at the surface
        for v in (lo[i], hi[i]):
            ax = [axes[k] if k != i else np.array([v]) for k in range(3)]
            faces.append(np.stack(np.meshgrid(*ax, indexing="ij"), -1).reshape(-1, 3))
    p = np.concatenate(faces)
    r = el.get("rotation")
    if r and r["angle"]:
        a = math.radians(r["angle"]); c, s = math.cos(a), math.sin(a); o = np.array(r["origin"], float)
        R = {"x": [[1, 0, 0], [0, c, -s], [0, s, c]], "y": [[c, 0, s], [0, 1, 0], [-s, 0, c]],
             "z": [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[r["axis"]]
        p = (p - o) @ np.array(R).T + o
    return p

def _same_frame(a, b):
    ra, rb = a.get("rotation"), b.get("rotation")
    if not (ra and ra["angle"]) and not (rb and rb["angle"]): return True
    return bool(ra and rb and ra["angle"] == rb["angle"] and ra["axis"] == rb["axis"] and ra["origin"] == rb["origin"])

def pieces(elements, gap=0.02):
    pts = [_points(e) for e in elements]
    boxes = [(p.min(0), p.max(0)) for p in pts]
    trees = [cKDTree(p) for p in pts]
    parent = list(range(len(elements)))
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]; i = parent[i]
        return i
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            if find(i) == find(j): continue
            if _same_frame(elements[i], elements[j]):
                (a0, a1), (b0, b1) = [(np.array(e["from"], float), np.array(e["to"], float)) for e in (elements[i], elements[j])]
                if np.all(a0 <= b1 + gap) and np.all(b0 <= a1 + gap):
                    parent[find(i)] = find(j)
                continue
            tol = gap + 0.1
            if np.any(boxes[i][0] > boxes[j][1] + tol) or np.any(boxes[j][0] > boxes[i][1] + tol): continue
            if trees[i].query(pts[j], k=1, distance_upper_bound=tol)[0].min() <= tol:
                parent[find(i)] = find(j)
    groups = {}
    for i in range(len(elements)): groups.setdefault(find(i), []).append(i)
    return list(groups.values())
