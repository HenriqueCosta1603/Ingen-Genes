"""InGen Genes - voxel T. rex (TEST, the mod does not use it), sculpted on the new sheet with voxel17.

Design px: Z = (panel_x - 200) * 0.40, Y = (184 - panel_y) * 0.40 (references/tyrannosaurus/sheet17/panel.png).
Side silhouette (back line, tail, neck, head) read from the sheet's side mask; widths from the sheet's front view:
chest ~16 wide, head ~14, thighs bulging out to ~29, lower legs ~5. Sections are rounded (superellipses), the
voxel is `VS` design px (0.5 = twice the resolution of a Minecraft pixel at this size)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parent / "s16"))
ROOT = HERE.parent.parent.parent
import voxel17 as V                    # noqa: E402
import species16 as S16                # noqa: E402

VS = 0.5
K, X0, G0 = 0.40, 200.0, 184.0


def mask_top():
    m = np.asarray(Image.open(ROOT / "references" / "tyrannosaurus" / "sheet17" / "side_mask.png")) > 127
    pts = []
    for x in range(m.shape[1]):
        col = np.nonzero(m[:, x])[0]
        if len(col):
            pts.append(((x - X0) * K, (G0 - col.min()) * K))
    pts = np.array(pts)
    # 5-tap median (the mask has 1 px speckles)
    ys = np.array([np.median(pts[max(0, i - 2):i + 3, 1]) for i in range(len(pts))])
    return pts[:, 0], ys


# ------------------------------------------------------------------------------------------------ profiles
_mz, _my = mask_top()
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
# mouth: palate (skull bottom) and jaw top, open like the sheet; the corner of the mouth at Z 23.5
PAL = V.ctrl([(23.5, 50.8), (30, 50.0), (38, 48.9), (46, 48.2), (48, 48.1)])
JAW = V.ctrl([(23.5, 50.6), (30, 48.8), (38, 46.9), (46, 45.5), (48, 45.3)])


def MOUTH(z):
    z = np.asarray(z, float)
    return np.where(z < 23.5, 50.5, (PAL(z) + JAW(z)) / 2.0)


Z_SPLIT = [(-1e9, -64, "tail_4"), (-64, -54, "tail_3"), (-54, -43, "tail_2"), (-43, -30, "tail_1"),
           (-30, 12, "body"), (12, 16.5, "neck_1"), (16.5, 20.5, "neck_2")]

BONES = [("body", None, (0, -16, 44)), ("tail_1", "body", (0, -30, 41)), ("tail_2", "tail_1", (0, -43, 38.8)),
         ("tail_3", "tail_2", (0, -54, 35.8)), ("tail_4", "tail_3", (0, -64, 31.5)),
         ("neck_1", "body", (0, 12, 45)), ("neck_2", "neck_1", (0, 16.5, 49.5)), ("head", "neck_2", (0, 20.5, 53)),
         ("jaw", "head", (0, 21.5, 50.3)),
         ("l_thigh", None, (9.0, -17, 42)), ("l_shin", "l_thigh", (8.8, -13.0, 21.5)),
         ("l_foot", "l_shin", (7.6, -18.8, 8.0)), ("l_toe", "l_foot", (7.6, -15.0, 2.0)),
         ("l_claw", "l_toe", (7.6, -7.0, 1.0)),
         ("l_arm", "body", (7.5, 9.5, 38.5)), ("l_forearm", "l_arm", (7.9, 8.4, 31.0)),
         ("l_hand", "l_forearm", (8.1, 11.4, 26.8))]


def trunk_bone(z, y):
    """bone owning a trunk point"""
    for z0, z1, b in Z_SPLIT:
        if z0 <= z < z1:
            return b
    return "head" if y >= MOUTH(z) else "jaw"


def build_grid():
    g = V.VoxelGrid(VS, (-16.0, 16.0), (-78.0, 50.0), (0.0, 66.0))
    L, E, B, W = V.Loft, V.Ellipsoid, V.Box, V.Where
    sides = (("l", 1.0), ("r", -1.0))

    # ---- teeth (upper on the head, lower on the jaw), conical: 2x2 voxel base, 1 voxel tip
    for z in np.arange(25.0, 46.6, 1.5):
        xo = float(WID(z)) - 0.8
        ln = 1.6 if 30 <= z <= 41 else 1.1
        for sx in (1, -1):
            x = sx * xo
            g.add("head", B(x - 0.5, x + 0.5, z, z + 1.0, PAL(z) - 0.6, PAL(z) + 0.2), "tooth")
            g.add("head", B(x - 0.25, x + 0.25, z + 0.25, z + 0.75, PAL(z) - ln, PAL(z) - 0.5), "tooth")
    for z in np.arange(26.0, 46.0, 1.5):
        xo = float(WID(z)) - 1.3
        ln = 1.2 if 30 <= z <= 40 else 0.9
        for sx in (1, -1):
            x = sx * xo
            g.add("jaw", B(x - 0.5, x + 0.5, z, z + 1.0, JAW(z) - 0.2, JAW(z) + 0.5), "tooth")
            g.add("jaw", B(x - 0.25, x + 0.25, z + 0.25, z + 0.75, JAW(z) + 0.4, JAW(z) + ln), "tooth")
    for x in (-1.75, -0.75, 0.25, 1.25):                        # front teeth (premaxilla)
        g.add("head", B(x, x + 0.5, 46.3, 46.8, PAL(46.5) - 1.2, PAL(46.5) + 0.2), "tooth")

    # ---- claws (before the toes / fingers that carry them)
    for s, sx in sides:
        for a, b, w in (((7.6, -6.8, 1.6), (7.6, -4.4, 0.4), 0.9), ((4.4, -9.8, 1.4), (4.1, -7.8, 0.4), 0.8),
                        ((10.8, -9.8, 1.4), (11.1, -7.8, 0.4), 0.8)):
            g.add(f"{s}_claw", L([(sx * a[0], a[1], a[2]), (sx * b[0], b[1], b[2])], [w, 0.4], [w, 0.35], n=2.0),
                  "claw")
        for xo in (7.3, 8.9):                                     # finger claws
            g.add(f"{s}_hand", L([(sx * xo, 13.5, 24.0), (sx * xo, 13.8, 22.6)], [0.5, 0.3], [0.45, 0.3]),
                  "claw")

    # ---- mouth: keep it open (everything between palate and jaw that is not a tooth)
    g.add(None, W(B(-9, 9, 23.5, 48.5, 40, 52), lambda X, Z, Y: (Y > JAW(Z)) & (Y < PAL(Z))), "mouth")

    # ---- trunk (one smooth solid split between the bones)
    zones = [(-76.5, -30, 2.2, 2.2, 0.0), (-30, 12, 2.1, 2.6, 0.12), (12, 20.5, 2.2, 2.4, 0.08),
             (20.5, 47.6, 2.6, 3.0, 0.18)]
    for z0, z1, nu, nd, tp in zones:
        T = V.Trunk(TOP, BOT, WID, z0, z1, nu, nd, tp)
        for bz0, bz1, bone in Z_SPLIT + [(20.5, 1e9, "head"), (20.5, 1e9, "jaw")]:
            if bz1 <= z0 or bz0 >= z1:
                continue
            if bone == "head":
                pred = lambda X, Z, Y: (Z >= 20.5) & (Y >= MOUTH(Z))
            elif bone == "jaw":
                pred = lambda X, Z, Y: (Z >= 20.5) & (Y < MOUTH(Z))
            else:
                pred = (lambda a, b: (lambda X, Z, Y: (Z >= a) & (Z < b)))(bz0, bz1)
            tag = {"body": "body", "neck_1": "neck", "neck_2": "neck", "head": "head", "jaw": "jaw"}.get(bone, "tail")
            g.add(bone, W(T, pred), tag)

    # ---- head bumps: brow (lacrimal) ridges, boss over the eye, cheek flare
    for sx in (1, -1):
        g.add("head", E((sx * 4.0, 25.5, 61.6), (1.3, 2.4, 0.9)), "brow")
        g.add("head", E((sx * 5.4, 29.8, 60.3), (0.9, 1.4, 0.9)), "brow")
        g.add("head", E((sx * 6.4, 24.5, 52.6), (1.0, 4.2, 2.0)), "head")

    # ---- dorsal scutes: low knobs along the midline
    for z in np.arange(-62.0, 14.0, 2.5):
        top = float(TOP(z + 0.5))
        bone = trunk_bone(z, top)
        g.add(bone, B(-0.5, 0.5, z, z + 1.0, top - 0.6, top + 0.3), "scute")

    # ---- legs
    for s, sx in sides:
        X = lambda v: sx * v
        # thigh: the big drumstick of the sheet, long front-to-back, rounding into the knee at Y ~19
        g.add(f"{s}_thigh", L([(X(8.4), -17.5, 41), (X(9.7), -16.0, 31.5), (X(9.5), -14.6, 25.5),
                               (X(8.9), -13.0, 21.5)],
                              [3.4, 4.3, 4.0, 3.0], [7.6, 7.6, 6.2, 3.6], [7.6, 8.4, 6.8, 3.8], cap=0.45), "thigh")
        g.add(f"{s}_shin", L([(X(8.8), -13.0, 21.5), (X(8.1), -16.2, 14.5), (X(7.6), -18.8, 8.0)],
                             [3.0, 2.5, 2.1], [3.4, 2.7, 2.2], [4.4, 3.5, 2.4]), "shin")
        g.add(f"{s}_foot", L([(X(7.6), -18.8, 8.0), (X(7.6), -14.8, 3.2)], [2.3, 2.2], [2.2, 2.0]), "foot")
        g.add(f"{s}_foot", L([(X(6.2), -18.0, 5.0), (X(5.6), -19.3, 3.6)], [0.6, 0.5], [0.6, 0.5]), "claw")
        g.add(f"{s}_toe", L([(X(7.6), -16.0, 1.7), (X(7.6), -10.0, 1.6), (X(7.6), -6.5, 1.3)],
                            [1.6, 1.4, 1.1], [1.7, 1.5, 1.2]), "toe")
        for xa, xb in ((6.1, 4.5), (9.1, 10.7)):
            g.add(f"{s}_toe", L([(X(xa), -15.5, 1.5), (X(xb), -9.5, 1.3)], [1.3, 1.0], [1.5, 1.2]), "toe")
        # arms: upper arm, forearm, palm and two fingers
        g.add(f"{s}_arm", L([(X(7.2), 9.5, 38.5), (X(7.9), 8.4, 31.0)], [1.8, 1.5], [2.0, 1.5], [1.8, 1.4]), "arm")
        g.add(f"{s}_forearm", L([(X(7.9), 8.4, 31.0), (X(8.1), 11.4, 26.8)], [1.5, 1.2], [1.4, 1.1]), "arm")
        g.add(f"{s}_hand", L([(X(8.1), 11.4, 26.8), (X(8.1), 12.3, 25.8)], [1.2, 1.0], [1.0, 0.9]), "hand")
        for xa, xb in ((7.5, 7.3), (8.7, 8.9)):
            g.add(f"{s}_hand", L([(X(xa), 12.0, 26.0), (X(xb), 13.4, 23.9)], [0.5, 0.45], [0.5, 0.45]), "hand")
    dropped = g.cleanup(keep_tags=("tooth", "claw"))
    g.dropped = dropped
    return g


def tyrannosaurus_vox():
    g = build_grid()
    m = V.build_model("tyrannosaurus", g, BONES, 4.0, 1.5, required=S16.REQUIRED.get("tyrannosaurus", []))
    m.spec16 = dict(feathered=[], eye=(30.4 / VS, 57.6 / VS), eye_r=1.0 / VS, nostril=(45.0 / VS, 54.8 / VS),
                    iris=(236, 170, 40), teeth=False, mouth_z0=21.5 / VS)
    m.vs = VS
    return m


def tyrannosaurus_faces():
    """same sculpture, exported with per-face UV (only the visible faces), both legs / arms built from the grid"""
    import voxface17 as VF
    g = build_grid()
    m = VF.build_model("tyrannosaurus", g, BONES, 4.0, 1.5, required=S16.REQUIRED.get("tyrannosaurus", []))
    m.spec16 = dict(feathered=[], eye=(30.4 / VS, 57.6 / VS), eye_r=1.0 / VS, nostril=(45.0 / VS, 54.8 / VS),
                    iris=(236, 170, 40), teeth=False, mouth_z0=21.5 / VS)
    m.vs = VS
    m.finalize()
    VF.pack_faces(m)
    return m


if __name__ == "__main__":
    import time
    t = time.time()
    m = tyrannosaurus_vox()
    print(f"built in {time.time() - t:.1f}s")
    m.finalize()
    n = sum(len(m.parts[b].cubes) for b in m.order)
    print("bones", len(m.order), "cubes", n, "voxels", int(m.vox.filled().sum()), "dropped", m.vox.dropped,
          "tex", m.tex_w, m.tex_h)
    for b, (nv, nb) in m.vox_stats.items():
        print(f"  {b:12s} voxels {nv:6d} boxes {nb:5d}")
