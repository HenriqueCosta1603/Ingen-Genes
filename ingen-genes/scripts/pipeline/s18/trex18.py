"""InGen Genes 2.0.18 (test) - T. rex voxel spec at 1 voxel = 1 design px = 1 Minecraft pixel (numpy only).

Blueprint (skill mc-visual-direction-3d), from the sheet "Ficha de Referencia: Dinossauros Voxel":
  archetype voxel_layered, target GeckoLib geo.json, ~4 blocks tall, ~8 blocks long, ~1.8 blocks wide (thighs).
  Side silhouette = the sheet's side mask (back line) + measured belly / head / mouth profiles; widths from the sheet's
  front view (chest ~16 px, head ~14, thighs out to ~28, lower legs ~5).
  Depth planes: eye 1 px inside a 2x2 orbit under a brow ridge that sticks out 1 px; lower jaw 1 px narrower than
  the skull on each side so the upper teeth overlap it; teeth alternate upper / lower every px; nostril pit; dorsal
  scutes every 3 px; thighs sit outside the body; arms hang free of the chest.
  Pivots on the joints (hip, knee, ankle, toes, shoulder, elbow, wrist, neck base, skull base, jaw hinge, tail roots);
  bone names kept from the mod (the Java renderer and animations use them).
Design px: Z = (panel_x - 200) * 0.40, Y = (184 - panel_y) * 0.40 (references/tyrannosaurus/sheet17/panel.png)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import vox18 as V                       # noqa: E402

ROOT = HERE.parent.parent.parent
VS = 1.0

_prof = json.loads((ROOT / "references" / "tyrannosaurus" / "sheet17" / "side_top.json").read_text())
_mz, _my = np.array(_prof["z"]), np.array(_prof["top"])
_HEAD_TOP = [(19, 60.0), (21, 61.3), (24, 61.9), (28, 62.0), (33, 61.8), (36, 61.5), (38, 60.2), (40, 58.5),
             (42, 57.6), (45, 56.6), (47.5, 55.6)]
_ht = V.ctrl(_HEAD_TOP)


def TOP(z):
    z = np.asarray(z, float)
    return np.where(z < 19, np.interp(z, _mz, _my), _ht(z))


BOT = V.ctrl([(-76, 22.2), (-74, 21.8), (-72, 22.5), (-70, 23.6), (-68, 24.8), (-66, 26.0), (-64, 27.0), (-62, 28.0),
              (-60, 29.0), (-56, 30.4), (-52, 31.8), (-48, 32.4), (-44, 32.6), (-40, 32.8), (-36, 32.6),
              (-32, 32.4), (-28, 32.4), (-22, 32.6), (-14, 32.4), (-6, 32.2), (2, 32.2), (8, 32.6), (11, 33.4),
              (13, 34.4), (15, 35.8), (17, 38.2), (19, 40.0), (21, 41.0), (26, 41.8), (34, 41.8), (42, 41.3),
              (45, 41.6), (47.5, 43.0)])
WID = V.ctrl([(-76, 0.6), (-73, 1.3), (-70, 1.9), (-64, 2.8), (-56, 3.6), (-48, 4.4), (-40, 5.2), (-33, 6.0),
              (-26, 6.6), (-18, 7.1), (-10, 7.7), (-2, 8.1), (4, 8.1), (9, 7.8), (13, 7.0), (17, 6.2), (20, 6.0),
              (23, 6.6), (27, 6.8), (31, 6.4), (35, 5.7), (39, 4.9), (43, 4.3), (46, 3.8), (47.5, 3.2)])
JAW_IN = 1.0                                            # the lower jaw is this much narrower on each side
PAL = V.ctrl([(23.5, 50.8), (30, 50.0), (38, 48.9), (46, 48.2), (48, 48.1)])
JAW = V.ctrl([(23.5, 50.6), (30, 48.6), (38, 46.6), (46, 45.2), (48, 45.0)])
EYE = (30.4, 57.6)                                      # (Z, Y) of the eye centre
NOSTRIL = (45.2, 55.0)
HEAD_ZONE = (20.5, 47.6, 2.6, 3.0, 0.18)                # z0, z1, n_up, n_dn, taper of the skull section


def MOUTH(z):
    z = np.asarray(z, float)
    return np.where(z < 23.5, 50.5, (PAL(z) + JAW(z)) / 2.0)


Z_SPLIT = [(-1e9, -64, "tail_4"), (-64, -54, "tail_3"), (-54, -43, "tail_2"), (-43, -30, "tail_1"),
           (-30, 12, "body"), (12, 16.5, "neck_1"), (16.5, 20.5, "neck_2")]

BONES = [("body", None, (0, -16, 44)), ("tail_1", "body", (0, -30, 41)), ("tail_2", "tail_1", (0, -43, 39)),
         ("tail_3", "tail_2", (0, -54, 36)), ("tail_4", "tail_3", (0, -64, 32)),
         ("neck_1", "body", (0, 12, 45)), ("neck_2", "neck_1", (0, 16.5, 50)), ("head", "neck_2", (0, 20.5, 53)),
         ("jaw", "head", (0, 22, 50)),
         ("l_thigh", None, (9, -17, 42)), ("l_shin", "l_thigh", (9, -13, 21.5)),
         ("l_foot", "l_shin", (8, -19, 8)), ("l_toe", "l_foot", (8, -15, 2)),
         ("l_claw", "l_toe", (8, -7, 1)),
         ("l_arm", "body", (7.5, 9.5, 38.5)), ("l_forearm", "l_arm", (8, 8.5, 31)),
         ("l_hand", "l_forearm", (8, 11.5, 27))]
REQUIRED = []
for _s in ("l", "r"):
    REQUIRED += [(f"{_s}_thigh", None), (f"{_s}_shin", f"{_s}_thigh"), (f"{_s}_foot", f"{_s}_shin"),
                 (f"{_s}_toe", f"{_s}_foot"), (f"{_s}_claw", f"{_s}_toe"),
                 (f"{_s}_arm", "body"), (f"{_s}_forearm", f"{_s}_arm"), (f"{_s}_hand", f"{_s}_forearm")]


def all_bones():
    """BONES plus the right side (x negated, parents renamed)"""
    out = list(BONES)
    for name, parent, (x, Z, Y) in BONES:
        if name.startswith("l_"):
            rp = "r_" + parent[2:] if parent and parent.startswith("l_") else parent
            out.append(("r_" + name[2:], rp, (-x, Z, Y)))
    return out


def trunk_bone(z, y):
    for z0, z1, b in Z_SPLIT:
        if z0 <= z < z1:
            return b
    return "head" if y >= MOUTH(z) else "jaw"


def vc(v):
    """centre of the voxel that contains v (the grid origin is on whole px)"""
    return float(np.floor(v)) + 0.5


def skull_x(z, y):
    """half-width of the skull surface at (Z, Y)"""
    z0, z1, nu, nd, tp = HEAD_ZONE
    T = V.Trunk(TOP, BOT, WID, z0, z1, nu, nd, tp)
    t, b = float(TOP(z)), float(BOT(z))
    c, h = (t + b) / 2, (t - b) / 2
    v = (y - c) / h
    W = float(WID(z)) * (1 - tp * min(max(v, 0), 1))
    n = nu if v > 0 else nd
    return W * max(0.0, 1 - abs(v) ** n) ** (1 / n), T


def outer_center(z, y):
    """x centre of the outermost skull voxel in the row (Z, Y) (left side, +x)"""
    xs = np.arange(0.5, 12.0, 1.0)
    _, T = skull_x(z, y)
    inside, _ = T.eval(xs, np.full_like(xs, z), np.full_like(xs, y))
    return float(xs[inside].max()) if inside.any() else None


def build_grid():
    g = V.VoxelGrid(VS, (-16.0, 16.0), (-78.0, 50.0), (0.0, 66.0))
    L, E, B, W = V.Loft, V.Ellipsoid, V.Box, V.Where
    sides = (("l", 1.0), ("r", -1.0))
    tiny = 0.4                                            # half-size of a one-voxel box around a voxel centre

    # ---- eyes: 2x2 orbit carved 1 px into the skull, the eye at the bottom, a brow ledge 1 px out above it
    ez, ey = EYE
    zc = [vc(ez) - 1.0, vc(ez)] if ez - np.floor(ez) < 0.5 else [vc(ez), vc(ez) + 1.0]
    yc = [vc(ey) - 1.0, vc(ey)] if ey - np.floor(ey) < 0.5 else [vc(ey), vc(ey) + 1.0]
    for s, sx in sides:
        for zz in zc:
            for yy in yc:
                xo = outer_center(zz, yy)
                if xo is None:
                    continue
                g.add("head", B(sx * (xo - 1) - tiny, sx * (xo - 1) + tiny, zz - tiny, zz + tiny, yy - tiny, yy + tiny),
                      "eye")
                g.add(None, B(sx * xo - tiny, sx * xo + tiny, zz - tiny, zz + tiny, yy - tiny, yy + tiny), "orbit")
        yb = yc[-1] + 1.0                                     # brow ledge: the row above the orbit, one px wider
        for zz in [zc[0] - 1.0] + zc + [zc[-1] + 1.0]:
            xo = outer_center(zz, yb)
            if xo is None:
                continue
            g.add("head", B(sx * (xo + 1) - tiny, sx * (xo + 1) + tiny, zz - tiny, zz + tiny, yb - tiny, yb + tiny),
                  "brow")
        # nostril: a one-px pit near the snout tip
        nz, ny = vc(NOSTRIL[0]), vc(NOSTRIL[1])
        xo = outer_center(nz, ny)
        if xo is not None:
            g.add(None, B(sx * xo - tiny, sx * xo + tiny, nz - tiny, nz + tiny, ny - tiny, ny + tiny), "nostril")

    # ---- teeth: one px wide, alternating (upper on even px, lower on odd px), longer in the middle of the row
    for z in np.arange(24.5, 46.6, 2.0):
        x = vc(float(WID(z)) - 0.9)
        ln = 2 if 29 <= z <= 41 else 1
        ytop = vc(float(PAL(z)) - 0.5)
        for sx in (1, -1):
            for k in range(ln):
                yy = ytop - k
                g.add("head", B(sx * x - tiny, sx * x + tiny, z - tiny, z + tiny, yy - tiny, yy + tiny), "tooth")
    for z in np.arange(25.5, 45.6, 2.0):
        x = vc(float(WID(z)) - JAW_IN - 0.9)
        ln = 2 if 30 <= z <= 40 else 1
        ybot = vc(float(JAW(z)) + 0.5)
        for sx in (1, -1):
            for k in range(ln):
                yy = ybot + k
                g.add("jaw", B(sx * x - tiny, sx * x + tiny, z - tiny, z + tiny, yy - tiny, yy + tiny), "tooth")
    for x in (-1.5, -0.5, 0.5, 1.5):                                  # premaxillary teeth at the front
        z = 46.5
        yy = vc(float(PAL(z)) - 0.5)
        g.add("head", B(x - tiny, x + tiny, z - tiny, z + tiny, yy - tiny, yy + tiny), "tooth")

    # ---- claws (before the toes / fingers that carry them)
    for s, sx in sides:
        for a, b, w in (((8.0, -6.8, 1.4), (8.0, -4.2, 0.5), 0.9), ((4.6, -9.8, 1.2), (4.2, -7.6, 0.5), 0.8),
                        ((11.2, -9.8, 1.2), (11.6, -7.6, 0.5), 0.8)):
            g.add(f"{s}_claw", L([(sx * a[0], a[1], a[2]), (sx * b[0], b[1], b[2])], [w, 0.5], [w, 0.5], n=2.0),
                  "claw")
        for xo in (7.5, 8.5):                                          # finger claws
            g.add(f"{s}_hand", L([(sx * xo, 13.4, 24.2), (sx * xo, 13.8, 22.6)], [0.6, 0.45], [0.6, 0.45]),
                  "claw")

    # ---- mouth: open between palate and jaw for the outer 2 px (lips and teeth), the inside is gum / tongue
    #      red, so the open mouth reads red from the side instead of showing the background through it
    inner = lambda z: np.maximum(WID(z) - JAW_IN - 2.2, 0.6)
    g.add("jaw", W(B(-9, 9, 23.5, 46.6, 40, 52),
                   lambda X, Z, Y: (Y > JAW(Z)) & (Y < PAL(Z)) & (np.abs(X) < inner(Z))), "mouthin")
    g.add(None, W(B(-9, 9, 23.5, 48.5, 40, 52), lambda X, Z, Y: (Y > JAW(Z)) & (Y < PAL(Z))), "mouth")

    # ---- trunk: one smooth solid split between the bones; the jaw is a narrower copy
    zones = [(-76.5, -30, 2.2, 2.2, 0.0), (-30, 12, 2.1, 2.6, 0.12), (12, 20.5, 2.2, 2.4, 0.08), HEAD_ZONE]
    for z0, z1, nu, nd, tp in zones:
        T = V.Trunk(TOP, BOT, WID, z0, z1, nu, nd, tp)
        TJ = V.Trunk(TOP, BOT, lambda z: np.maximum(WID(z) - JAW_IN, 0.6), z0, z1, nu, nd, tp)
        for bz0, bz1, bone in Z_SPLIT + [(20.5, 1e9, "head"), (20.5, 1e9, "jaw")]:
            if bz1 <= z0 or bz0 >= z1:
                continue
            solid = T
            if bone == "head":
                pred = lambda X, Z, Y: (Z >= 20.5) & (Y >= MOUTH(Z))
            elif bone == "jaw":
                pred = lambda X, Z, Y: (Z >= 20.5) & (Y < MOUTH(Z))
                solid = TJ
            else:
                pred = (lambda a, b: (lambda X, Z, Y: (Z >= a) & (Z < b)))(bz0, bz1)
            tag = {"body": "body", "neck_1": "neck", "neck_2": "neck", "head": "head", "jaw": "jaw"}.get(bone, "tail")
            g.add(bone, W(solid, pred), tag)

    # ---- head bumps: lacrimal horns in front of the eye, cheek (jugal) flare
    for sx in (1, -1):
        g.add("head", E((sx * 4.0, 25.5, 61.6), (1.3, 2.4, 0.9)), "brow")
        g.add("head", E((sx * 6.4, 24.5, 52.6), (1.0, 4.2, 2.0)), "head")

    # ---- dorsal scutes: 2 px wide knobs every 3 px along the midline
    for z in np.arange(-61.5, 14.0, 3.0):
        top = float(TOP(z))
        bone = trunk_bone(z, top)
        yy = vc(top + 0.5)
        g.add(bone, B(-1 + 0.1, 1 - 0.1, z - tiny, z + tiny, yy - tiny, yy + tiny), "scute")

    # ---- legs
    for s, sx in sides:
        X = lambda v: sx * v
        g.add(f"{s}_thigh", L([(X(8.4), -17.5, 41), (X(9.7), -16.0, 31.5), (X(9.5), -14.6, 25.5),
                               (X(8.9), -13.0, 21.5)],
                              [3.4, 4.3, 4.0, 3.0], [7.6, 7.6, 6.2, 3.6], [7.6, 8.4, 6.8, 3.8], cap=0.45), "thigh")
        g.add(f"{s}_shin", L([(X(8.8), -13.0, 21.5), (X(8.1), -16.2, 14.5), (X(7.8), -18.8, 8.0)],
                             [3.0, 2.5, 2.2], [3.4, 2.7, 2.3], [4.4, 3.5, 2.5]), "shin")
        g.add(f"{s}_foot", L([(X(7.8), -18.8, 8.0), (X(8.0), -14.8, 3.2)], [2.4, 2.3], [2.3, 2.1]), "foot")
        g.add(f"{s}_foot", L([(X(6.2), -18.0, 5.0), (X(5.6), -19.3, 3.6)], [0.7, 0.6], [0.7, 0.6]), "claw")
        g.add(f"{s}_toe", L([(X(8.0), -16.0, 1.7), (X(8.0), -10.0, 1.6), (X(8.0), -6.5, 1.4)],
                            [1.7, 1.5, 1.2], [1.8, 1.6, 1.3]), "toe")
        for xa, xb in ((6.4, 4.7), (9.6, 11.2)):
            g.add(f"{s}_toe", L([(X(xa), -15.5, 1.5), (X(xb), -9.5, 1.4)], [1.4, 1.1], [1.6, 1.3]), "toe")
        # arms: upper arm, forearm, palm and two fingers
        g.add(f"{s}_arm", L([(X(7.2), 9.5, 38.5), (X(7.9), 8.4, 31.0)], [1.9, 1.6], [2.1, 1.6], [1.9, 1.5]), "arm")
        g.add(f"{s}_forearm", L([(X(7.9), 8.4, 31.0), (X(8.1), 11.4, 26.8)], [1.6, 1.3], [1.5, 1.2]), "arm")
        g.add(f"{s}_hand", L([(X(8.1), 11.4, 26.8), (X(8.1), 12.3, 25.8)], [1.3, 1.1], [1.1, 1.0]), "hand")
        for xa, xb in ((7.5, 7.5), (8.5, 8.5)):
            g.add(f"{s}_hand", L([(X(xa), 12.0, 26.0), (X(xb), 13.4, 23.9)], [0.6, 0.55], [0.6, 0.55]), "hand")
    g.dropped = g.cleanup(keep_tags=("tooth", "claw", "eye", "brow", "scute", "mouthin"))
    return g


def boxes(g):
    """greedy boxes per bone: {bone: [(lo, hi, visible faces)]}"""
    out = {}
    for name, _, _ in all_bones():
        if name not in g.bones:
            continue
        bid = g.bones.index(name)
        mask = g.owner == bid
        if not mask.any():
            continue
        out[name] = [(lo, hi, V.visible_faces(g.owner, bid, lo, hi)) for lo, hi in V.best_greedy(mask)]
    return out


if __name__ == "__main__":
    import time
    t = time.time()
    g = build_grid()
    bx = boxes(g)
    n = sum(len(v) for v in bx.values())
    f = sum(sum(vis.values()) for v in bx.values() for _, _, vis in v)
    print(f"built in {time.time() - t:.1f}s: voxels {int(g.filled().sum())} dropped {g.dropped} cubes {n} faces {f}")
    print({t: int((g.tag[g.filled()] == g.tags.index(t)).sum()) for t in g.tags})
