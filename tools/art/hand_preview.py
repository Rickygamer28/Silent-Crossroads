"""Preview an item model the way Minecraft 1.21.1 draws it in first and third person.

Follows the vanilla transform chain:
  first person  ItemInHandRenderer: translate(0.56, -0.52, -0.72) for the right hand at rest (swing and equip 0),
                then the model's firstperson_righthand display, then translate(-0.5); fov 70 (the hand's fixed fov).
  third person  LivingEntityRenderer: rotY(180 - yaw), scale(-1,-1,1), scale(0.9375), translate(0,-1.501,0);
                ItemInHandLayer: right arm pivot (-5,2,0)px rotated by the ITEM arm pose (xRot -pi/10),
                rotX(-90), rotY(180), translate(1/16, 0.125, -0.625); then thirdperson_righthand, translate(-0.5).
  ItemTransform.apply: translate(t/16), rotationXYZ(rx, ry, rz) (= Rx*Ry*Rz), scale.
The player is drawn as plain coloured boxes (no skin texture). Painter's algorithm per texel, 2x supersampled.
"""
import json, math
import numpy as np
from PIL import Image, ImageDraw
from model_preview import faces_of, default_uv

def T(x, y, z):
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None):
    y = x if y is None else y; z = x if z is None else z
    return np.diag([x, y, z, 1.0])
def Rx(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[1:3, 1:3] = [[c, -s], [s, c]]; return m
def Ry(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0, 0] = c; m[0, 2] = s; m[2, 0] = -s; m[2, 2] = c; return m
def Rz(d):
    a = math.radians(d); c, s = math.cos(a), math.sin(a); m = np.eye(4); m[0:2, 0:2] = [[c, -s], [s, c]]; return m

def item_transform(disp):
    r = disp.get("rotation", [0, 0, 0]); t = disp.get("translation", [0, 0, 0]); s = disp.get("scale", [1, 1, 1])
    return T(*(v / 16 for v in t)) @ Rx(r[0]) @ Ry(r[1]) @ Rz(r[2]) @ S(*s)

def look_at(eye, target):
    eye = np.array(eye, float); f = np.array(target, float) - eye; f /= np.linalg.norm(f)
    r = np.cross(f, [0, 1, 0]); r /= np.linalg.norm(r); u = np.cross(r, f)
    m = np.eye(4); m[0, :3] = r; m[1, :3] = u; m[2, :3] = -f; m[:3, 3] = -m[:3, :3] @ eye
    return m

LIGHT = np.array([0.2, 1.0, -0.7]); LIGHT /= np.linalg.norm(LIGHT)

def item_quads(model, textures, tints, M):
    """Texel quads of an item model (pixel space) placed by M (pixel/16 → world)."""
    out = []
    for el in model["elements"]:
        R = None
        if "rotation" in el:
            r = el["rotation"]; o = np.array(r["origin"], float)
            R = ({"x": Rx, "y": Ry, "z": Rz}[r["axis"]](r["angle"])[:3, :3], o)
        for f, face in el["faces"].items():
            A, B, C, D = [np.array(p, float) for p in faces_of(el)[f]]
            u0, v0, u1, v1 = face.get("uv", default_uv(el, f))
            tex = textures[face["texture"].lstrip("#")]; tw, th = tex.size
            tint = tints.get(face.get("tintindex"), (255, 255, 255))
            nu = max(1, int(round(abs(u1 - u0)))); nv = max(1, int(round(abs(v1 - v0))))
            for i in range(nu):
                for j in range(nv):
                    def P(s, t):
                        p = (A + (B - A) * s) * (1 - t) + (D + (C - D) * s) * t
                        if R: p = R[0] @ (p - R[1]) + R[1]
                        return p
                    pts = [P(i / nu, j / nv), P((i + 1) / nu, j / nv), P((i + 1) / nu, (j + 1) / nv), P(i / nu, (j + 1) / nv)]
                    tu = u0 + (u1 - u0) * (i + .5) / nu; tv = v0 + (v1 - v0) * (j + .5) / nv
                    c = tex.getpixel((min(tw - 1, int(tu * tw / 16)), min(th - 1, int(tv * th / 16))))
                    if c[3] < 10: continue
                    col = [c[k] * tint[k] / 255 for k in range(3)]
                    out.append(([(M @ np.append(p / 16, 1))[:3] for p in pts], col))
    return out

def box_quads(lo, hi, M, col, n=4):
    out = []
    el = {"from": lo, "to": hi}
    for f, corners in faces_of(el).items():
        A, B, C, D = [np.array(p, float) for p in corners]
        for i in range(n):
            for j in range(n):
                def P(s, t): return (A + (B - A) * s) * (1 - t) + (D + (C - D) * s) * t
                pts = [P(i / n, j / n), P((i + 1) / n, j / n), P((i + 1) / n, (j + 1) / n), P(i / n, (j + 1) / n)]
                out.append(([(M @ np.append(p / 16, 1))[:3] for p in pts], col))
    return out

def draw(quads, view, w, h, fov=70, bg=None, ss=2):
    W, H = w * ss, h * ss
    img = bg.resize((W, H)) if bg else Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fy = 1 / math.tan(math.radians(fov) / 2); fx = fy * H / W
    items = []
    for pts, col in quads:
        v = [(view @ np.append(p, 1))[:3] for p in pts]
        if any(p[2] > -0.05 for p in v): continue
        n = np.cross(pts[1] - pts[0], pts[3] - pts[0]); ln = np.linalg.norm(n)
        if ln == 0: continue
        n /= ln
        vn = view[:3, :3] @ n
        centre = sum(v) / 4
        if np.dot(vn, centre) > 0: continue           # back face
        sh = 0.62 + 0.38 * max(0.0, float(np.dot(n, LIGHT)))
        poly = [((p[0] / -p[2] * fx + 1) * W / 2, (1 - p[1] / -p[2] * fy) * H / 2) for p in v]
        items.append((float(np.linalg.norm(centre)), poly, tuple(int(min(255, c * sh)) for c in col) + (255,)))
    for _, poly, col in sorted(items, key=lambda q: -q[0]):
        d.polygon(poly, fill=col)
    return img.resize((w, h), Image.LANCZOS)

def first_person(model, textures, tints, display, swing=0.0):
    M = T(0.56, -0.52, -0.72)
    if swing:
        f = math.sin(swing * swing * math.pi); f1 = math.sin(math.sqrt(swing) * math.pi)
        M = T(-0.4 * math.sin(math.sqrt(swing) * math.pi), 0.2 * math.sin(math.sqrt(swing) * math.pi * 2),
              -0.2 * math.sin(swing * math.pi)) @ M
        M = M @ Ry(45 - 20 * f) @ Rz(-20 * f1) @ Rx(-80 * f1) @ Ry(-45)
    M = M @ item_transform(display["firstperson_righthand"]) @ T(-.5, -.5, -.5)
    return item_quads(model, textures, tints, M), np.eye(4)

SKIN, SHIRT, PANTS, HAIR, SHOE = (196, 150, 118), (60, 160, 170), (60, 60, 150), (70, 50, 35), (90, 90, 90)

def third_person(model, textures, tints, display, yaw=0.0, pose="item"):
    E = Ry(180 - yaw) @ S(-1, -1, 1) @ S(0.9375) @ T(0, -1.501, 0)
    def part(pivot, rot=(0, 0, 0)):
        return E @ T(*(v / 16 for v in pivot)) @ Rz(math.degrees(rot[2])) @ Ry(math.degrees(rot[1])) @ Rx(math.degrees(rot[0]))
    arm_rot = (-math.pi / 10, 0, 0)          # HumanoidModel ArmPose.ITEM: xRot*0.5 - pi/10
    left_rot = (0, 0, 0)
    if pose == "crossbow":                   # AnimationUtils.animateCrossbowHold, head straight ahead
        arm_rot = (-math.pi / 2 + 0.1, -0.3, 0)
        left_rot = (-1.5, 0.6, 0)
    q = []
    q += box_quads([-4, -8, -4], [4, 0, 4], part((0, 0, 0)), SKIN)
    q += box_quads([-4.2, -8.2, -4.2], [4.2, -6, 4.2], part((0, 0, 0)), HAIR)
    q += box_quads([-4, 0, -2], [4, 12, 2], part((0, 0, 0)), SHIRT)
    q += box_quads([-3, -2, -2], [1, 4, 2], part((-5, 2, 0), arm_rot), SHIRT)
    q += box_quads([-3, 4, -2], [1, 10, 2], part((-5, 2, 0), arm_rot), SKIN)
    q += box_quads([-1, -2, -2], [3, 4, 2], part((5, 2, 0), left_rot), SHIRT)
    q += box_quads([-1, 4, -2], [3, 10, 2], part((5, 2, 0), left_rot), SKIN)
    for x in (-1.9, 1.9):
        q += box_quads([-2, 0, -2], [2, 10, 2], part((x, 12, 0)), PANTS)
        q += box_quads([-2, 10, -2], [2, 12, 2], part((x, 12, 0)), SHOE)
    H = hand_frame(arm_rot, yaw)
    H = H @ item_transform(display["thirdperson_righthand"]) @ T(-.5, -.5, -.5)
    return q + item_quads(model, textures, tints, H)

def hand_frame(arm_rot, yaw=0.0):
    """World transform of the right hand, where a third person item's display transform starts."""
    E = Ry(180 - yaw) @ S(-1, -1, 1) @ S(0.9375) @ T(0, -1.501, 0)
    P = E @ T(-5 / 16, 2 / 16, 0) @ Rz(math.degrees(arm_rot[2])) @ Ry(math.degrees(arm_rot[1])) @ Rx(math.degrees(arm_rot[0]))
    return P @ Rx(-90) @ Ry(180) @ T(1 / 16, 0.125, -0.625)

